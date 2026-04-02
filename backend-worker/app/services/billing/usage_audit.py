"""Central usage event recording and counter updates."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models.billing import BillingSubscription, UsageCounter, UsageEvent
from app.services.billing.catalog import PlanDefinition, UsageMetricKey
from app.services.billing.usage import count_active_alerts, increment_usage_counter


def record_usage_event(
    db: Session,
    *,
    user_id,
    metric_key: UsageMetricKey,
    event_name: str,
    quantity: int,
    subscription: BillingSubscription | None,
    plan: PlanDefinition | None,
    metadata: dict[str, Any] | None = None,
) -> UsageEvent:
    event = UsageEvent(
        user_id=user_id,
        subscription_id=subscription.id if subscription is not None else None,
        metric_key=metric_key.value,
        event_name=event_name,
        quantity=quantity,
        plan_slug=plan.slug.value if plan is not None else None,
        billing_interval=plan.billing_interval if plan is not None else None,
        metadata_json=metadata or {},
    )
    db.add(event)
    db.flush()
    return event


def record_metered_usage(
    db: Session,
    *,
    subscription: BillingSubscription,
    plan: PlanDefinition,
    metric_key: UsageMetricKey,
    event_name: str,
    quantity: int = 1,
    metadata: dict[str, Any] | None = None,
) -> tuple[UsageCounter, UsageEvent]:
    counter = increment_usage_counter(
        db,
        subscription=subscription,
        plan=plan,
        metric_key=metric_key,
        quantity=quantity,
    )
    event = record_usage_event(
        db,
        user_id=subscription.user_id,
        metric_key=metric_key,
        event_name=event_name,
        quantity=quantity,
        subscription=subscription,
        plan=plan,
        metadata=metadata,
    )
    return counter, event


def record_active_alert_snapshot(
    db: Session,
    *,
    user_id,
    subscription: BillingSubscription | None,
    plan: PlanDefinition | None,
    event_name: str,
    active_alert_count: int | None = None,
    metadata: dict[str, Any] | None = None,
) -> UsageEvent:
    active_count = active_alert_count if active_alert_count is not None else count_active_alerts(db, user_id)
    payload = {
        "active_alerts": active_count,
        "limit": plan.limits.active_alerts if plan is not None else 0,
    }
    if metadata:
        payload.update(metadata)
    return record_usage_event(
        db,
        user_id=user_id,
        metric_key=UsageMetricKey.ACTIVE_ALERTS,
        event_name=event_name,
        quantity=active_count,
        subscription=subscription,
        plan=plan,
        metadata=payload,
    )
