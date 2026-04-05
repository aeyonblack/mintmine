"""Billing state resolution for authenticated users."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable
import uuid

from sqlalchemy.orm import Session

from app.models.billing import BillingSubscription
from app.models.user import User
from app.services.billing.catalog import (
    PlanDefinition,
    PlanSlug,
    SubscriptionStatus,
    coerce_provider_status,
    coerce_plan_slug,
    coerce_subscription_status,
    get_plan_definition,
    get_plan_definition_for_variant_id,
)
from app.services.billing.usage import resolve_period_bounds


@dataclass(frozen=True)
class ResolvedBillingState:
    plan_slug: PlanSlug | None
    subscription_status: SubscriptionStatus
    provider_status: str | None
    billing_gate_required: bool
    plan: PlanDefinition | None
    subscription_id: uuid.UUID | None = None


_STATUS_PRIORITY = {
    SubscriptionStatus.ACTIVE: 0,
    SubscriptionStatus.PAST_DUE: 1,
    SubscriptionStatus.CANCELLED: 2,
    SubscriptionStatus.EXPIRED: 3,
    SubscriptionStatus.NONE: 4,
}


def _utc_timestamp(value: datetime | None) -> float:
    if value is None:
        return 0.0
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.timestamp()


def _subscription_plan(subscription: BillingSubscription) -> PlanDefinition | None:
    return get_plan_definition_for_variant_id(
        subscription.provider_variant_id,
        fallback_plan_slug=subscription.plan_slug,
    ) or get_plan_definition(subscription.plan_slug)


def _effective_subscription_status(
    subscription: BillingSubscription | None,
    *,
    as_of: datetime | None = None,
) -> SubscriptionStatus:
    status = coerce_subscription_status(subscription.status if subscription else None)
    if subscription is None:
        return status

    period_end = resolve_period_bounds(subscription, _subscription_plan(subscription))[1]
    if period_end is None:
        return status

    if period_end.tzinfo is None:
        period_end = period_end.replace(tzinfo=timezone.utc)

    now = as_of or datetime.now(timezone.utc)
    if period_end <= now and status in {
        SubscriptionStatus.ACTIVE,
        SubscriptionStatus.PAST_DUE,
        SubscriptionStatus.CANCELLED,
    }:
        return SubscriptionStatus.EXPIRED

    return status


def select_primary_subscription(
    subscriptions: Iterable[BillingSubscription],
) -> BillingSubscription | None:
    candidates = list(subscriptions)
    if not candidates:
        return None

    def sort_key(subscription: BillingSubscription) -> tuple[int, float, float]:
        status = _effective_subscription_status(subscription)
        priority = _STATUS_PRIORITY.get(status, _STATUS_PRIORITY[SubscriptionStatus.NONE])
        period_end = resolve_period_bounds(subscription, _subscription_plan(subscription))[1]
        return (
            priority,
            -_utc_timestamp(period_end),
            -_utc_timestamp(subscription.updated_at or subscription.created_at),
        )

    return min(candidates, key=sort_key)


def resolve_billing_state(user: User, subscription: BillingSubscription | None) -> ResolvedBillingState:
    status = _effective_subscription_status(subscription)
    provider_status = coerce_provider_status(subscription.status if subscription else None)
    plan = _subscription_plan(subscription) if subscription is not None else None
    plan_slug = plan.slug if plan is not None else None

    billing_gate_required = (
        user.account_status == "active"
        and user.onboarding_status == "completed"
        and status is not SubscriptionStatus.ACTIVE
    )

    return ResolvedBillingState(
        plan_slug=plan_slug,
        subscription_status=status,
        provider_status=provider_status,
        billing_gate_required=billing_gate_required,
        plan=plan,
        subscription_id=subscription.id if subscription is not None else None,
    )


def get_user_billing_state(db: Session, user: User) -> ResolvedBillingState:
    subscriptions = (
        db.query(BillingSubscription)
        .filter(BillingSubscription.user_id == user.id)
        .all()
    )
    primary_subscription = select_primary_subscription(subscriptions)
    return resolve_billing_state(user, primary_subscription)


__all__ = [
    "ResolvedBillingState",
    "get_user_billing_state",
    "resolve_billing_state",
    "select_primary_subscription",
]
