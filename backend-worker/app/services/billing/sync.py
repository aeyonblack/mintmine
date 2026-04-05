"""Webhook ingestion and local billing state synchronization."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import uuid

from sqlalchemy.orm import Session

from app.models.billing import BillingCustomer, BillingEvent, BillingInvoice, BillingSubscription
from app.services.billing.catalog import (
    BillingPeriod,
    PlanDefinition,
    SubscriptionStatus,
    coerce_subscription_status,
    coerce_billing_period,
    coerce_plan_slug,
    get_plan_definition,
    get_plan_definition_for_variant_id,
)
from app.services.billing.config import get_lemonsqueezy_config
from app.services.billing.errors import BillingError
from app.services.billing.usage import (
    advance_period_window,
    ensure_usage_counters_for_subscription,
    period_delta_for_plan,
    resolve_period_bounds,
)


def _utcnow() -> datetime:
    return datetime.utcnow()


def _utc_naive(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def _parse_iso_datetime(value) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    normalized = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def _payload_data(payload: dict) -> dict:
    data = payload.get("data")
    return data if isinstance(data, dict) else {}


def _payload_attributes(payload: dict) -> dict:
    attributes = _payload_data(payload).get("attributes")
    return attributes if isinstance(attributes, dict) else {}


def _payload_relationships(payload: dict) -> dict:
    relationships = _payload_data(payload).get("relationships")
    return relationships if isinstance(relationships, dict) else {}


def _payload_meta(payload: dict) -> dict:
    meta = payload.get("meta")
    return meta if isinstance(meta, dict) else {}


def extract_event_name(payload: dict) -> str:
    return str(_payload_meta(payload).get("event_name") or "").strip().lower()


def extract_store_id(payload: dict) -> str | None:
    attributes = _payload_attributes(payload)
    relationships = _payload_relationships(payload)
    store_id = attributes.get("store_id")
    if store_id is not None:
        return str(store_id)
    store = relationships.get("store")
    if isinstance(store, dict):
        data = store.get("data")
        if isinstance(data, dict) and data.get("id") is not None:
            return str(data["id"])
    return None


def verify_store_id(payload: dict) -> None:
    expected_store_id = get_lemonsqueezy_config().store_id
    payload_store_id = extract_store_id(payload)
    if payload_store_id and payload_store_id != expected_store_id:
        raise BillingError(
            "BILLING_WEBHOOK_STORE_MISMATCH",
            "Webhook payload was sent for an unexpected store.",
            status_code=400,
            details={"expected_store_id": expected_store_id, "actual_store_id": payload_store_id},
        )


def build_webhook_event_id(raw_body: bytes) -> str:
    return hashlib.sha256(raw_body).hexdigest()


def _extract_custom_data(payload: dict) -> dict:
    custom_data = _payload_meta(payload).get("custom_data")
    return custom_data if isinstance(custom_data, dict) else {}


def _coerce_uuid(value) -> uuid.UUID | None:
    if value is None:
        return None
    try:
        return uuid.UUID(str(value))
    except (ValueError, TypeError):
        return None


def _coerce_int(value, *, default: int = 0) -> int:
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(round(value))
    if isinstance(value, str):
        try:
            return int(float(value.strip()))
        except ValueError:
            return default
    return default


def _extract_customer_id(payload: dict) -> str | None:
    data = _payload_data(payload)
    attributes = _payload_attributes(payload)
    if data.get("type") == "customers" and data.get("id") is not None:
        return str(data["id"])
    customer_id = attributes.get("customer_id")
    return str(customer_id) if customer_id is not None else None


def _extract_subscription_id(payload: dict) -> str | None:
    data = _payload_data(payload)
    attributes = _payload_attributes(payload)
    if data.get("type") == "subscriptions" and data.get("id") is not None:
        return str(data["id"])
    subscription_id = attributes.get("subscription_id")
    return str(subscription_id) if subscription_id is not None else None


def _extract_variant_id(payload: dict) -> str | None:
    variant_id = _payload_attributes(payload).get("variant_id")
    return str(variant_id) if variant_id is not None else None


def _extract_email(payload: dict) -> str | None:
    attributes = _payload_attributes(payload)
    for key in ("user_email", "email"):
        value = attributes.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _lookup_user_id(
    db: Session,
    *,
    custom_data: dict,
    provider_customer_id: str | None,
    provider_subscription_id: str | None,
) -> uuid.UUID | None:
    direct_user_id = _coerce_uuid(custom_data.get("user_id"))
    if direct_user_id is not None:
        return direct_user_id

    if provider_subscription_id:
        subscription = (
            db.query(BillingSubscription)
            .filter(BillingSubscription.provider_subscription_id == provider_subscription_id)
            .first()
        )
        if subscription is not None:
            return subscription.user_id

    if provider_customer_id:
        customer = (
            db.query(BillingCustomer)
            .filter(BillingCustomer.provider_customer_id == provider_customer_id)
            .first()
        )
        if customer is not None:
            return customer.user_id

    return None


def _lookup_subscription(
    db: Session,
    *,
    provider_subscription_id: str | None,
) -> BillingSubscription | None:
    if not provider_subscription_id:
        return None
    return (
        db.query(BillingSubscription)
        .filter(BillingSubscription.provider_subscription_id == provider_subscription_id)
        .first()
    )


def _resolve_plan_definition(
    *,
    provider_variant_id: str | None,
    custom_data: dict,
    existing_subscription: BillingSubscription | None,
) -> PlanDefinition | None:
    fallback_plan_slug = coerce_plan_slug(custom_data.get("plan_slug")) or coerce_plan_slug(
        existing_subscription.plan_slug if existing_subscription else None
    )
    fallback_billing_period = coerce_billing_period(custom_data.get("billing_period"))
    return get_plan_definition_for_variant_id(
        provider_variant_id,
        fallback_plan_slug=fallback_plan_slug,
        fallback_billing_period=fallback_billing_period,
    ) or get_plan_definition(fallback_plan_slug, BillingPeriod.MONTH)


def _resolve_period_start(
    *,
    existing_subscription: BillingSubscription | None,
    next_period_end: datetime | None,
    plan: PlanDefinition | None,
) -> datetime | None:
    next_period_end = _utc_naive(next_period_end)
    if next_period_end is None:
        return _utc_naive(existing_subscription.current_period_start) if existing_subscription is not None else None
    if existing_subscription is not None and existing_subscription.current_period_end is not None:
        existing_period_end = _utc_naive(existing_subscription.current_period_end)
        existing_period_start = _utc_naive(existing_subscription.current_period_start)
        if existing_period_end is not None and existing_period_end < next_period_end:
            return existing_period_end
        if existing_period_start is not None:
            return existing_period_start
    if plan is None:
        return None
    candidate = BillingSubscription(current_period_end=next_period_end, current_period_start=None)
    return resolve_period_bounds(candidate, plan)[0]


def _resolve_next_period_end(
    *,
    existing_subscription: BillingSubscription | None,
    parsed_period_end: datetime | None,
    plan: PlanDefinition | None,
    event_name: str,
) -> datetime | None:
    next_period_end = _utc_naive(parsed_period_end)
    if event_name not in {"subscription_payment_success", "subscription_payment_recovered", "order_created"}:
        return next_period_end

    if existing_subscription is None or existing_subscription.current_period_end is None or plan is None:
        return next_period_end

    existing_period_end = _utc_naive(existing_subscription.current_period_end)
    if existing_period_end is None:
        return next_period_end
    if next_period_end is not None and next_period_end > existing_period_end:
        return next_period_end

    return existing_period_end + period_delta_for_plan(plan)


def _upsert_customer(
    db: Session,
    *,
    user_id,
    provider_customer_id: str | None,
    email_snapshot: str | None,
    provider_store_id: str | None,
) -> BillingCustomer | None:
    customer = None
    if provider_customer_id:
        customer = (
            db.query(BillingCustomer)
            .filter(BillingCustomer.provider_customer_id == provider_customer_id)
            .first()
        )
    if customer is None and user_id is not None:
        customer = (
            db.query(BillingCustomer)
            .filter(BillingCustomer.user_id == user_id, BillingCustomer.provider == "lemonsqueezy")
            .first()
        )

    if customer is None:
        if user_id is None:
            return None
        customer = BillingCustomer(user_id=user_id, provider="lemonsqueezy")
        db.add(customer)

    if provider_customer_id:
        customer.provider_customer_id = provider_customer_id
    if provider_store_id:
        customer.provider_store_id = str(provider_store_id)
    if email_snapshot:
        customer.email_snapshot = email_snapshot
    db.flush()
    return customer


def _upsert_subscription(
    db: Session,
    payload: dict,
    *,
    custom_data: dict,
    event_name: str,
) -> BillingSubscription | None:
    attributes = _payload_attributes(payload)
    provider_customer_id = _extract_customer_id(payload)
    provider_subscription_id = _extract_subscription_id(payload)
    existing_subscription = _lookup_subscription(db, provider_subscription_id=provider_subscription_id)
    user_id = _lookup_user_id(
        db,
        custom_data=custom_data,
        provider_customer_id=provider_customer_id,
        provider_subscription_id=provider_subscription_id,
    )
    provider_variant_id = _extract_variant_id(payload)
    plan = _resolve_plan_definition(
        provider_variant_id=provider_variant_id,
        custom_data=custom_data,
        existing_subscription=existing_subscription,
    )
    if provider_subscription_id is None or user_id is None or plan is None:
        return existing_subscription

    customer = _upsert_customer(
        db,
        user_id=user_id,
        provider_customer_id=provider_customer_id,
        email_snapshot=_extract_email(payload),
        provider_store_id=extract_store_id(payload),
    )

    subscription = existing_subscription
    if subscription is None:
        subscription = BillingSubscription(
            user_id=user_id,
            provider="lemonsqueezy",
            provider_subscription_id=provider_subscription_id,
            plan_slug=plan.slug.value,
        )
        db.add(subscription)

    parsed_period_end = _parse_iso_datetime(attributes.get("renews_at")) or _parse_iso_datetime(
        attributes.get("ends_at")
    )
    next_period_end = _resolve_next_period_end(
        existing_subscription=existing_subscription,
        parsed_period_end=parsed_period_end,
        plan=plan,
        event_name=event_name,
    )
    subscription.user_id = user_id
    subscription.billing_customer_id = customer.id if customer is not None else subscription.billing_customer_id
    subscription.provider_subscription_id = provider_subscription_id
    subscription.provider_product_id = str(attributes.get("product_id")) if attributes.get("product_id") is not None else subscription.provider_product_id
    subscription.provider_variant_id = provider_variant_id or subscription.provider_variant_id
    subscription.provider_order_id = str(attributes.get("order_id")) if attributes.get("order_id") is not None else subscription.provider_order_id
    subscription.checkout_id = str(attributes.get("checkout_id")) if attributes.get("checkout_id") is not None else subscription.checkout_id
    subscription.plan_slug = plan.slug.value
    subscription.status = str(attributes.get("status") or subscription.status or "active").lower()
    subscription.cancel_at_period_end = bool(attributes.get("cancelled")) or subscription.status == "cancelled"
    subscription.current_period_end = next_period_end
    subscription.current_period_start = _resolve_period_start(
        existing_subscription=existing_subscription,
        next_period_end=next_period_end,
        plan=plan,
    )
    subscription.trial_ends_at = _parse_iso_datetime(attributes.get("trial_ends_at"))
    subscription.ended_at = _parse_iso_datetime(attributes.get("ends_at"))
    db.flush()
    ensure_usage_counters_for_subscription(db, subscription, plan)
    return subscription


def reconcile_stale_subscription_periods(db: Session) -> int:
    subscriptions = (
        db.query(BillingSubscription)
        .filter(BillingSubscription.provider == "lemonsqueezy")
        .all()
    )

    updated = 0
    for subscription in subscriptions:
        plan = _resolve_plan_definition(
            provider_variant_id=subscription.provider_variant_id,
            custom_data={},
            existing_subscription=subscription,
        )
        if plan is None:
            continue

        status = coerce_subscription_status(subscription.status)
        if status is not SubscriptionStatus.ACTIVE:
            continue

        period_start, period_end = resolve_period_bounds(subscription, plan)
        if period_start is None or period_end is None:
            continue

        latest_paid_invoice = (
            db.query(BillingInvoice)
            .filter(
                BillingInvoice.subscription_id == subscription.id,
                BillingInvoice.status == "paid",
                BillingInvoice.paid_at.isnot(None),
            )
            .order_by(BillingInvoice.paid_at.desc())
            .first()
        )
        paid_at = _utc_naive(latest_paid_invoice.paid_at) if latest_paid_invoice is not None else None
        if paid_at is None:
            continue
        if paid_at <= period_end:
            continue

        next_period_start, next_period_end = advance_period_window(
            period_start,
            period_end,
            plan,
            as_of=paid_at,
        )
        if next_period_start is None or next_period_end is None:
            continue

        subscription.current_period_start = next_period_start
        subscription.current_period_end = next_period_end
        ended_at = _utc_naive(subscription.ended_at)
        if ended_at is not None and ended_at <= next_period_end:
            subscription.ended_at = None
        ensure_usage_counters_for_subscription(db, subscription, plan)
        updated += 1

    return updated


def _resolve_invoice_status(event_name: str, raw_status) -> str:
    if event_name == "order_refunded":
        return "refunded"
    if event_name == "subscription_payment_failed":
        return "failed"
    if event_name in {"subscription_payment_success", "subscription_payment_recovered", "order_created"}:
        return "paid"
    if isinstance(raw_status, str) and raw_status.strip():
        return raw_status.strip().lower()
    return "paid"


def _extract_invoice_url(payload: dict) -> str | None:
    attributes = _payload_attributes(payload)
    urls = attributes.get("urls")
    if not isinstance(urls, dict):
        return None
    for key in ("receipt", "invoice", "download_invoice", "customer_portal"):
        value = urls.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _upsert_invoice(
    db: Session,
    payload: dict,
    *,
    event_name: str,
    custom_data: dict,
    subscription: BillingSubscription | None,
) -> BillingInvoice | None:
    data = _payload_data(payload)
    attributes = _payload_attributes(payload)
    provider_invoice_id = data.get("id") or attributes.get("invoice_id") or attributes.get("order_id")
    if provider_invoice_id is None:
        return None

    provider_subscription_id = _extract_subscription_id(payload)
    if subscription is None:
        subscription = _lookup_subscription(db, provider_subscription_id=provider_subscription_id)

    user_id = _lookup_user_id(
        db,
        custom_data=custom_data,
        provider_customer_id=_extract_customer_id(payload),
        provider_subscription_id=provider_subscription_id,
    )
    invoice = (
        db.query(BillingInvoice)
        .filter(BillingInvoice.provider_invoice_id == str(provider_invoice_id))
        .first()
    )
    if invoice is None:
        invoice = BillingInvoice(
            provider="lemonsqueezy",
            provider_invoice_id=str(provider_invoice_id),
        )
        db.add(invoice)

    invoice.user_id = user_id or invoice.user_id
    invoice.subscription_id = subscription.id if subscription is not None else invoice.subscription_id
    invoice.provider_order_id = str(attributes.get("order_id")) if attributes.get("order_id") is not None else invoice.provider_order_id
    invoice.provider_order_item_id = (
        str(attributes.get("order_item_id")) if attributes.get("order_item_id") is not None else invoice.provider_order_item_id
    )
    invoice.currency = str(attributes.get("currency") or invoice.currency or "USD").upper()
    invoice.subtotal_cents = _coerce_int(attributes.get("subtotal"), default=invoice.subtotal_cents or 0)
    invoice.total_cents = _coerce_int(attributes.get("total"), default=invoice.total_cents or 0)
    invoice.status = _resolve_invoice_status(event_name, attributes.get("status"))
    invoice.invoice_url = _extract_invoice_url(payload) or invoice.invoice_url
    invoice.due_at = _parse_iso_datetime(attributes.get("due_at")) or invoice.due_at
    invoice.paid_at = _parse_iso_datetime(attributes.get("paid_at")) or _parse_iso_datetime(attributes.get("created_at")) or invoice.paid_at
    db.flush()
    return invoice


def _apply_event_status_to_subscription(
    subscription: BillingSubscription | None,
    *,
    event_name: str,
) -> None:
    if subscription is None:
        return
    if event_name == "subscription_payment_failed":
        subscription.status = "past_due"
    elif event_name in {"subscription_payment_success", "subscription_payment_recovered"}:
        subscription.status = "active"
    elif event_name == "subscription_cancelled":
        subscription.status = "cancelled"
    elif event_name == "subscription_expired":
        subscription.status = "expired"
        if subscription.ended_at is None:
            subscription.ended_at = _utcnow()


@dataclass(frozen=True)
class WebhookProcessResult:
    event_type: str
    duplicate: bool
    processed: bool


def process_lemonsqueezy_webhook(
    db: Session,
    *,
    raw_body: bytes,
    payload: dict,
) -> WebhookProcessResult:
    event_name = extract_event_name(payload)
    provider_event_id = build_webhook_event_id(raw_body)
    existing_event = (
        db.query(BillingEvent)
        .filter(BillingEvent.provider == "lemonsqueezy", BillingEvent.provider_event_id == provider_event_id)
        .first()
    )
    if existing_event is not None and existing_event.processing_status in {"processed", "ignored"}:
        return WebhookProcessResult(event_type=existing_event.event_type, duplicate=True, processed=True)

    if existing_event is None:
        existing_event = BillingEvent(
            provider="lemonsqueezy",
            provider_event_id=provider_event_id,
            event_type=event_name or "unknown",
            processing_status="pending",
            payload_json=payload,
        )
        db.add(existing_event)
        db.commit()
        db.refresh(existing_event)

    try:
        verify_store_id(payload)
        custom_data = _extract_custom_data(payload)
        subscription = _upsert_subscription(db, payload, custom_data=custom_data, event_name=event_name)
        if subscription is None and event_name.startswith("subscription_"):
            subscription = _lookup_subscription(db, provider_subscription_id=_extract_subscription_id(payload))
        _apply_event_status_to_subscription(subscription, event_name=event_name)

        if extract_event_name(payload) == "customer_updated" or _payload_data(payload).get("type") == "customers":
            _upsert_customer(
                db,
                user_id=_lookup_user_id(
                    db,
                    custom_data=custom_data,
                    provider_customer_id=_extract_customer_id(payload),
                    provider_subscription_id=_extract_subscription_id(payload),
                ),
                provider_customer_id=_extract_customer_id(payload),
                email_snapshot=_extract_email(payload),
                provider_store_id=extract_store_id(payload),
            )

        invoice = None
        if event_name in {
            "subscription_payment_success",
            "subscription_payment_failed",
            "subscription_payment_recovered",
            "order_created",
            "order_refunded",
        } or _payload_data(payload).get("type") in {"orders", "subscription-invoices"}:
            invoice = _upsert_invoice(
                db,
                payload,
                event_name=event_name,
                custom_data=custom_data,
                subscription=subscription,
            )

        existing_event.user_id = subscription.user_id if subscription is not None else existing_event.user_id
        existing_event.subscription_id = subscription.id if subscription is not None else existing_event.subscription_id
        existing_event.processing_status = "processed"
        existing_event.processed_at = _utcnow()
        db.commit()
        return WebhookProcessResult(event_type=event_name, duplicate=False, processed=True)
    except Exception:
        db.rollback()
        event = db.query(BillingEvent).filter(BillingEvent.id == existing_event.id).first()
        if event is not None:
            event.processing_status = "failed"
            event.processed_at = _utcnow()
            db.commit()
        raise
