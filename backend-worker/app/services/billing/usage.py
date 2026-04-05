"""Usage counters and current-period metric helpers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.billing import BillingSubscription, UsageCounter
from app.services.billing.catalog import PlanDefinition, UsageMetricKey


@dataclass(frozen=True)
class UsageMetricSnapshot:
    metric_key: UsageMetricKey
    used: int
    limit: int
    remaining: int


@dataclass(frozen=True)
class UsageSnapshot:
    period_start: datetime | None
    period_end: datetime | None
    metrics: dict[UsageMetricKey, UsageMetricSnapshot]


def _utc_naive(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def period_delta_for_plan(plan: PlanDefinition | None) -> timedelta:
    if plan is None:
        return timedelta(days=30)
    if plan.billing_interval == "year":
        return timedelta(days=365)
    if plan.billing_interval == "week":
        return timedelta(days=7)
    if plan.billing_interval == "day":
        return timedelta(days=1)
    return timedelta(days=30)


def advance_period_window(
    period_start: datetime | None,
    period_end: datetime | None,
    plan: PlanDefinition | None,
    *,
    as_of: datetime | None = None,
) -> tuple[datetime | None, datetime | None]:
    start = _utc_naive(period_start)
    end = _utc_naive(period_end)
    if start is None or end is None:
        return start, end

    delta = period_delta_for_plan(plan)
    target = _utc_naive(as_of) or datetime.utcnow()
    while end <= target:
        start = end
        end = end + delta

    return start, end


def resolve_period_bounds(
    subscription: BillingSubscription | None,
    plan: PlanDefinition | None,
) -> tuple[datetime | None, datetime | None]:
    if subscription is None:
        return None, None

    delta = period_delta_for_plan(plan)
    period_end = _utc_naive(subscription.current_period_end)
    period_start = _utc_naive(subscription.current_period_start)

    if period_end is None:
        period_end = _utc_naive(subscription.trial_ends_at)

    if period_end is None and period_start is None:
        return None, None

    if period_end is None and period_start is not None:
        period_end = period_start + delta
    elif period_end is not None and period_start is None:
        period_start = period_end - delta

    if period_start and period_end and period_end <= period_start:
        period_start = period_end - delta

    return period_start, period_end


def get_or_create_usage_counter(
    db: Session,
    *,
    user_id,
    subscription_id,
    metric_key: UsageMetricKey,
    period_start: datetime,
    period_end: datetime,
) -> UsageCounter:
    counter = (
        db.query(UsageCounter)
        .filter(
            UsageCounter.user_id == user_id,
            UsageCounter.metric_key == metric_key.value,
            UsageCounter.period_start == period_start,
            UsageCounter.period_end == period_end,
        )
        .first()
    )
    if counter is not None:
        return counter

    counter = UsageCounter(
        user_id=user_id,
        subscription_id=subscription_id,
        metric_key=metric_key.value,
        period_start=period_start,
        period_end=period_end,
        quantity=0,
    )
    db.add(counter)
    db.flush()
    return counter


def ensure_usage_counters_for_subscription(
    db: Session,
    subscription: BillingSubscription | None,
    plan: PlanDefinition | None,
) -> list[UsageCounter]:
    period_start, period_end = resolve_period_bounds(subscription, plan)
    if subscription is None or period_start is None or period_end is None:
        return []

    counters = []
    for metric_key in (UsageMetricKey.SEARCH_REQUESTS, UsageMetricKey.ALERT_RUNS):
        counters.append(
            get_or_create_usage_counter(
                db,
                user_id=subscription.user_id,
                subscription_id=subscription.id,
                metric_key=metric_key,
                period_start=period_start,
                period_end=period_end,
            )
        )
    return counters


def increment_usage_counter(
    db: Session,
    *,
    subscription: BillingSubscription,
    plan: PlanDefinition,
    metric_key: UsageMetricKey,
    quantity: int = 1,
) -> UsageCounter:
    period_start, period_end = resolve_period_bounds(subscription, plan)
    if period_start is None or period_end is None:
        raise ValueError("Subscription does not have an active billing period")

    counter = get_or_create_usage_counter(
        db,
        user_id=subscription.user_id,
        subscription_id=subscription.id,
        metric_key=metric_key,
        period_start=period_start,
        period_end=period_end,
    )
    counter.quantity += quantity
    db.flush()
    return counter


def count_active_alerts(db: Session, user_id, *, exclude_alert_id=None) -> int:
    query = (
        db.query(Alert)
        .filter(
            Alert.user_id == user_id,
            Alert.enabled == True,
            Alert.is_once_off == False,
        )
    )
    if exclude_alert_id is not None:
        query = query.filter(Alert.id != exclude_alert_id)
    return query.count()


def _metric_limit(plan: PlanDefinition | None, metric_key: UsageMetricKey) -> int:
    if plan is None:
        return 0
    if metric_key is UsageMetricKey.SEARCH_REQUESTS:
        return plan.limits.search_units_per_period
    if metric_key is UsageMetricKey.ALERT_RUNS:
        return plan.limits.alert_runs_per_period
    if metric_key is UsageMetricKey.ACTIVE_ALERTS:
        return plan.limits.active_alerts
    return 0


def build_usage_snapshot(
    db: Session,
    *,
    user_id,
    subscription: BillingSubscription | None,
    plan: PlanDefinition | None,
) -> UsageSnapshot:
    period_start, period_end = resolve_period_bounds(subscription, plan)
    counter_quantities: dict[UsageMetricKey, int] = {
        UsageMetricKey.SEARCH_REQUESTS: 0,
        UsageMetricKey.ALERT_RUNS: 0,
    }

    if subscription is not None and period_start is not None and period_end is not None:
        for metric_key in (UsageMetricKey.SEARCH_REQUESTS, UsageMetricKey.ALERT_RUNS):
            counter = get_or_create_usage_counter(
                db,
                user_id=user_id,
                subscription_id=subscription.id,
                metric_key=metric_key,
                period_start=period_start,
                period_end=period_end,
            )
            counter_quantities[metric_key] = int(counter.quantity or 0)

    active_alerts = count_active_alerts(db, user_id)
    metrics: dict[UsageMetricKey, UsageMetricSnapshot] = {}
    for metric_key, used in {
        UsageMetricKey.SEARCH_REQUESTS: counter_quantities[UsageMetricKey.SEARCH_REQUESTS],
        UsageMetricKey.ALERT_RUNS: counter_quantities[UsageMetricKey.ALERT_RUNS],
        UsageMetricKey.ACTIVE_ALERTS: active_alerts,
    }.items():
        limit = _metric_limit(plan, metric_key)
        metrics[metric_key] = UsageMetricSnapshot(
            metric_key=metric_key,
            used=used,
            limit=limit,
            remaining=max(limit - used, 0) if limit > 0 else 0,
        )

    return UsageSnapshot(period_start=period_start, period_end=period_end, metrics=metrics)
