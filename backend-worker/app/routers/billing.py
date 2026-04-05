"""Billing APIs and Lemon Squeezy webhook ingestion."""

from __future__ import annotations

from datetime import datetime
import hashlib
import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.lib.user_context import resolve_user_context
from app.models.billing import BillingCustomer, BillingInvoice, BillingSubscription
from app.models.user import User
from app.services.billing.catalog import (
    BillingPeriod,
    PlanDefinition,
    PlanSlug,
    UsageMetricKey,
    coerce_billing_period,
    coerce_plan_slug,
    get_plan_catalog,
    get_plan_definition,
    variant_id_for_billing_period,
)
from app.services.billing.config import get_lemonsqueezy_config
from app.services.billing.entitlements import resolve_entitlements_for_user
from app.services.billing.errors import BillingError
from app.services.billing.provider import LemonSqueezyClient
from app.services.billing.sync import process_lemonsqueezy_webhook
from app.services.billing.usage import resolve_period_bounds


router = APIRouter(prefix="/api", tags=["billing"])


class BillingPlanLimitsResponse(BaseModel):
    search_units_per_period: int
    active_alerts: int
    alert_runs_per_period: int
    max_limit_per_source: int
    history_retention_days: int


class BillingPlanFeaturesResponse(BaseModel):
    realtime_alerts: bool
    review_mining: bool
    deep_search: bool
    advanced_sources: bool


class BillingPlanResponse(BaseModel):
    slug: str
    display_name: str
    price_cents: int
    yearly_price_cents: int
    yearly_discount_percent: int
    billing_interval: str
    monthly_checkout_available: bool
    yearly_checkout_available: bool
    sources: list[str]
    search_modes: list[str]
    search_time_ranges: list[str]
    search_result_limits: list[int]
    realtime_interval_minutes: list[int]
    delivery_channels: list[str]
    limits: BillingPlanLimitsResponse
    features: BillingPlanFeaturesResponse
    current: bool = False


class BillingSummaryResponse(BaseModel):
    plan_slug: str | None = None
    subscription_status: str
    provider_status: str | None = None
    billing_gate_required: bool
    trial_eligible: bool
    cancel_at_period_end: bool
    current_period_start: datetime | None = None
    current_period_end: datetime | None = None
    trial_ends_at: datetime | None = None
    ended_at: datetime | None = None
    customer_portal_available: bool
    current_plan: BillingPlanResponse | None = None
    available_plans: list[BillingPlanResponse]


class BillingInvoiceResponse(BaseModel):
    id: str
    currency: str
    subtotal_cents: int
    total_cents: int
    status: str
    invoice_url: str | None = None
    due_at: datetime | None = None
    paid_at: datetime | None = None
    created_at: datetime


class BillingUsageMetricResponse(BaseModel):
    metric_key: str
    used: int
    limit: int
    remaining: int


class BillingUsageResponse(BaseModel):
    plan_slug: str | None = None
    period_start: datetime | None = None
    period_end: datetime | None = None
    metrics: list[BillingUsageMetricResponse]


class BillingCheckoutRequest(BaseModel):
    plan_slug: str = Field(..., min_length=1)
    billing_period: str | None = None
    success_path: str | None = None
    cancel_path: str | None = None


class BillingCheckoutResponse(BaseModel):
    checkout_url: str


class BillingPortalResponse(BaseModel):
    url: str


class BillingWebhookResponse(BaseModel):
    ok: bool
    duplicate: bool
    event_type: str


def _sanitize_internal_path(value: str | None, *, fallback: str) -> str:
    if not value:
        return fallback
    trimmed = value.strip()
    if not trimmed.startswith("/"):
        return fallback
    if trimmed.startswith("//") or "://" in trimmed:
        return fallback
    return trimmed


def _absolute_app_url(path: str) -> str:
    config = get_lemonsqueezy_config()
    return f"{config.app_url}{path}"


def _plan_to_response(plan: PlanDefinition, *, current_plan_slug: PlanSlug | None) -> BillingPlanResponse:
    return BillingPlanResponse(
        slug=plan.slug.value,
        display_name=plan.display_name,
        price_cents=plan.price_cents,
        yearly_price_cents=plan.yearly_price_cents,
        yearly_discount_percent=plan.yearly_discount_percent,
        billing_interval=plan.billing_interval,
        monthly_checkout_available=bool(plan.provider_mapping.lemonsqueezy_monthly_variant_id),
        yearly_checkout_available=bool(plan.provider_mapping.lemonsqueezy_yearly_variant_id),
        sources=list(plan.sources),
        search_modes=list(plan.search_modes),
        search_time_ranges=list(plan.search_time_ranges),
        search_result_limits=list(plan.search_result_limits),
        realtime_interval_minutes=list(plan.realtime_interval_minutes),
        delivery_channels=list(plan.delivery_channels),
        limits=BillingPlanLimitsResponse(
            search_units_per_period=plan.limits.search_units_per_period,
            active_alerts=plan.limits.active_alerts,
            alert_runs_per_period=plan.limits.alert_runs_per_period,
            max_limit_per_source=plan.limits.max_limit_per_source,
            history_retention_days=plan.limits.history_retention_days,
        ),
        features=BillingPlanFeaturesResponse(
            realtime_alerts=plan.features.realtime_alerts,
            review_mining=plan.features.review_mining,
            deep_search=plan.features.deep_search,
            advanced_sources=plan.features.advanced_sources,
        ),
        current=current_plan_slug == plan.slug,
    )


def _get_user_or_404(db: Session, request: Request) -> User:
    user_ctx = resolve_user_context(request)
    user = db.query(User).filter(User.id == user_ctx.user_id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get("/billing/summary", response_model=BillingSummaryResponse)
async def get_billing_summary(request: Request, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, request)
    entitlements = resolve_entitlements_for_user(db, user)
    available_plans = [
        _plan_to_response(plan, current_plan_slug=entitlements.billing_state.plan_slug)
        for _, plan in sorted(get_plan_catalog().items(), key=lambda item: item[1].price_cents)
    ]
    current_plan = entitlements.plan
    customer = (
        db.query(BillingCustomer)
        .filter(BillingCustomer.user_id == user.id, BillingCustomer.provider == "lemonsqueezy")
        .first()
    )
    has_subscription_history = (
        db.query(BillingSubscription.id)
        .filter(BillingSubscription.user_id == user.id, BillingSubscription.provider == "lemonsqueezy")
        .first()
        is not None
    )
    has_invoice_history = (
        db.query(BillingInvoice.id)
        .filter(BillingInvoice.user_id == user.id, BillingInvoice.provider == "lemonsqueezy")
        .first()
        is not None
    )
    subscription = entitlements.subscription
    period_start, period_end = resolve_period_bounds(subscription, entitlements.plan)
    return BillingSummaryResponse(
        plan_slug=entitlements.billing_state.plan_slug.value if entitlements.billing_state.plan_slug else None,
        subscription_status=entitlements.billing_state.subscription_status.value,
        provider_status=entitlements.billing_state.provider_status,
        billing_gate_required=entitlements.billing_state.billing_gate_required,
        trial_eligible=not has_subscription_history and not has_invoice_history,
        cancel_at_period_end=bool(subscription.cancel_at_period_end) if subscription is not None else False,
        current_period_start=period_start,
        current_period_end=period_end,
        trial_ends_at=subscription.trial_ends_at if subscription is not None else None,
        ended_at=subscription.ended_at if subscription is not None else None,
        customer_portal_available=bool(customer and customer.provider_customer_id),
        current_plan=_plan_to_response(current_plan, current_plan_slug=entitlements.billing_state.plan_slug)
        if current_plan is not None
        else None,
        available_plans=available_plans,
    )


@router.get("/billing/invoices", response_model=list[BillingInvoiceResponse])
async def list_billing_invoices(request: Request, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, request)
    invoices = (
        db.query(BillingInvoice)
        .filter(BillingInvoice.user_id == user.id, BillingInvoice.provider == "lemonsqueezy")
        .order_by(BillingInvoice.created_at.desc())
        .all()
    )
    return [
        BillingInvoiceResponse(
            id=invoice.provider_invoice_id,
            currency=invoice.currency,
            subtotal_cents=invoice.subtotal_cents,
            total_cents=invoice.total_cents,
            status=invoice.status,
            invoice_url=invoice.invoice_url,
            due_at=invoice.due_at,
            paid_at=invoice.paid_at,
            created_at=invoice.created_at,
        )
        for invoice in invoices
    ]


@router.get("/usage", response_model=BillingUsageResponse)
async def get_usage(request: Request, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, request)
    entitlements = resolve_entitlements_for_user(db, user)
    metric_order = [
        UsageMetricKey.SEARCH_REQUESTS,
        UsageMetricKey.ALERT_RUNS,
        UsageMetricKey.ACTIVE_ALERTS,
    ]
    return BillingUsageResponse(
        plan_slug=entitlements.billing_state.plan_slug.value if entitlements.billing_state.plan_slug else None,
        period_start=entitlements.usage.period_start,
        period_end=entitlements.usage.period_end,
        metrics=[
            BillingUsageMetricResponse(
                metric_key=metric_key.value,
                used=entitlements.usage.metrics[metric_key].used,
                limit=entitlements.usage.metrics[metric_key].limit,
                remaining=entitlements.usage.metrics[metric_key].remaining,
            )
            for metric_key in metric_order
        ],
    )


@router.post("/billing/checkout", response_model=BillingCheckoutResponse)
async def create_checkout(
    payload: BillingCheckoutRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    user = _get_user_or_404(db, request)
    plan_slug = coerce_plan_slug(payload.plan_slug)
    if plan_slug is None:
        raise BillingError(
            "BILLING_PLAN_UNAVAILABLE",
            "Requested billing plan is not available.",
            status_code=400,
        )

    billing_period = coerce_billing_period(payload.billing_period)
    plan = get_plan_definition(plan_slug, billing_period)
    if plan is None:
        raise BillingError(
            "BILLING_PLAN_UNAVAILABLE",
            "Requested billing plan is not available.",
            status_code=400,
        )

    variant_id = variant_id_for_billing_period(plan.provider_mapping, billing_period)
    if not variant_id:
        raise BillingError(
            "BILLING_PLAN_UNAVAILABLE",
            "Requested billing plan is not configured for checkout.",
            status_code=400,
            details={"plan_slug": plan_slug.value, "billing_period": billing_period.value},
        )

    success_path = _sanitize_internal_path(
        payload.success_path,
        fallback=(
            f"/settings/billing?checkout=success&plan={plan_slug.value}&period={billing_period.value}"
        ),
    )
    cancel_path = _sanitize_internal_path(
        payload.cancel_path,
        fallback=(
            f"/settings/billing?checkout=cancelled&plan={plan_slug.value}&period={billing_period.value}"
        ),
    )
    client = LemonSqueezyClient()
    result = await client.create_checkout(
        variant_id=variant_id,
        user=user,
        success_url=_absolute_app_url(success_path),
        cancel_url=cancel_path,
        plan_slug=plan_slug.value,
        billing_period=billing_period.value,
    )
    return BillingCheckoutResponse(checkout_url=result.checkout_url)


@router.post("/billing/portal", response_model=BillingPortalResponse)
async def create_customer_portal(request: Request, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, request)
    customer = (
        db.query(BillingCustomer)
        .filter(BillingCustomer.user_id == user.id, BillingCustomer.provider == "lemonsqueezy")
        .first()
    )
    if customer is None or not customer.provider_customer_id:
        raise BillingError(
            "BILLING_PORTAL_UNAVAILABLE",
            "No Lemon Squeezy customer record exists for this account.",
            status_code=404,
        )

    client = LemonSqueezyClient()
    url = await client.get_customer_portal_url(customer.provider_customer_id)
    return BillingPortalResponse(url=url)


@router.post("/webhooks/lemonsqueezy", response_model=BillingWebhookResponse)
async def lemonsqueezy_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_signature: str | None = Header(default=None, alias="X-Signature"),
):
    raw_body = await request.body()
    config = get_lemonsqueezy_config()
    expected_signature = hmac.new(
        config.webhook_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()
    if not x_signature or not hmac.compare_digest(expected_signature, x_signature.strip()):
        raise BillingError(
            "BILLING_WEBHOOK_SIGNATURE_INVALID",
            "Webhook signature verification failed.",
            status_code=401,
        )

    try:
        payload = await request.json()
    except Exception as exc:
        raise BillingError(
            "BILLING_WEBHOOK_INVALID_JSON",
            "Webhook payload is not valid JSON.",
            status_code=400,
        ) from exc
    if not isinstance(payload, dict):
        raise BillingError(
            "BILLING_WEBHOOK_INVALID_JSON",
            "Webhook payload is not valid JSON.",
            status_code=400,
        )

    result = process_lemonsqueezy_webhook(db, raw_body=raw_body, payload=payload)
    return BillingWebhookResponse(ok=True, duplicate=result.duplicate, event_type=result.event_type)
