"""Billing gate, plan checks, and quota enforcement."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from sqlalchemy.orm import Session

from app.models.billing import BillingSubscription
from app.models.user import User
from app.services.billing.catalog import (
    PlanDefinition,
    PlanSlug,
    UsageMetricKey,
    get_upgrade_plan_slug,
)
from app.services.billing.errors import BillingError
from app.services.billing.state import ResolvedBillingState, resolve_billing_state, select_primary_subscription
from app.services.billing.usage import UsageSnapshot, build_usage_snapshot, count_active_alerts


BILLING_GATE_BLOCKED_PREFIXES: tuple[str, ...] = (
    "/api/search",
    "/api/reviews",
    "/api/alerts",
    "/api/inbox",
    "/api/engagement",
)


@dataclass(frozen=True)
class ResolvedEntitlements:
    user: User
    subscription: BillingSubscription | None
    billing_state: ResolvedBillingState
    usage: UsageSnapshot

    @property
    def plan(self) -> PlanDefinition | None:
        return self.billing_state.plan

def _lookup_primary_subscription(db: Session, user_id) -> BillingSubscription | None:
    subscriptions = (
        db.query(BillingSubscription)
        .filter(BillingSubscription.user_id == user_id)
        .all()
    )
    return select_primary_subscription(subscriptions)


def resolve_entitlements_for_user(db: Session, user: User) -> ResolvedEntitlements:
    subscription = _lookup_primary_subscription(db, user.id)
    billing_state = resolve_billing_state(user, subscription)
    usage = build_usage_snapshot(
        db,
        user_id=user.id,
        subscription=subscription,
        plan=billing_state.plan,
    )
    return ResolvedEntitlements(
        user=user,
        subscription=subscription,
        billing_state=billing_state,
        usage=usage,
    )


def should_enforce_billing_gate(path: str) -> bool:
    for prefix in BILLING_GATE_BLOCKED_PREFIXES:
        if path == prefix or path.startswith(prefix + "/"):
            return True
    return False


def _required_plan_slug(plan_slug: PlanSlug | None) -> str | None:
    upgrade_plan = get_upgrade_plan_slug(plan_slug)
    return upgrade_plan.value if upgrade_plan is not None else None


def _base_error_details(entitlements: ResolvedEntitlements) -> dict[str, object]:
    return {
        "plan_slug": entitlements.billing_state.plan_slug.value if entitlements.billing_state.plan_slug else None,
        "required_plan": _required_plan_slug(entitlements.billing_state.plan_slug),
        "subscription_status": entitlements.billing_state.subscription_status.value,
        "upgrade_path": "/settings/billing",
    }


def ensure_not_billing_gated(entitlements: ResolvedEntitlements) -> None:
    if entitlements.billing_state.billing_gate_required:
        details = _base_error_details(entitlements)
        if details["required_plan"] is None:
            details["required_plan"] = PlanSlug.BUILDER.value
        raise BillingError(
            "BILLING_REQUIRED",
            "An active subscription is required to access this feature.",
            status_code=402,
            details=details,
        )


def ensure_search_mode_allowed(entitlements: ResolvedEntitlements, mode: str) -> None:
    plan = entitlements.plan
    if plan is None or mode not in plan.search_modes:
        details = _base_error_details(entitlements)
        details["search_mode"] = mode
        raise BillingError(
            "FEATURE_NOT_AVAILABLE",
            "This search mode is not available on your current plan.",
            status_code=403,
            details=details,
        )


def ensure_sources_allowed(entitlements: ResolvedEntitlements, sources: Iterable[str]) -> None:
    plan = entitlements.plan
    if plan is None:
        ensure_not_billing_gated(entitlements)
        return
    requested = [source for source in sources if source not in plan.sources]
    if requested:
        details = _base_error_details(entitlements)
        details["sources"] = requested
        raise BillingError(
            "FEATURE_NOT_AVAILABLE",
            "One or more requested sources are not available on your current plan.",
            status_code=403,
            details=details,
        )


def ensure_limit_per_source(entitlements: ResolvedEntitlements, limit_per_source: int) -> None:
    plan = entitlements.plan
    if plan is None:
        ensure_not_billing_gated(entitlements)
        return
    if limit_per_source > plan.limits.max_limit_per_source:
        details = _base_error_details(entitlements)
        details["limit_per_source"] = limit_per_source
        details["max_limit_per_source"] = plan.limits.max_limit_per_source
        raise BillingError(
            "FEATURE_NOT_AVAILABLE",
            "Requested search depth exceeds the current plan limit.",
            status_code=403,
            details=details,
        )


def ensure_search_time_range_allowed(entitlements: ResolvedEntitlements, time_range: str) -> None:
    plan = entitlements.plan
    if plan is None:
        ensure_not_billing_gated(entitlements)
        return
    if time_range not in plan.search_time_ranges:
        details = _base_error_details(entitlements)
        details["time_range"] = time_range
        details["allowed_time_ranges"] = list(plan.search_time_ranges)
        raise BillingError(
            "FEATURE_NOT_AVAILABLE",
            "This search period is not available on your current plan.",
            status_code=403,
            details=details,
        )


def ensure_search_result_limit_allowed(entitlements: ResolvedEntitlements, result_limit: int) -> None:
    plan = entitlements.plan
    if plan is None:
        ensure_not_billing_gated(entitlements)
        return
    if result_limit not in plan.search_result_limits:
        details = _base_error_details(entitlements)
        details["result_limit"] = result_limit
        details["allowed_result_limits"] = list(plan.search_result_limits)
        raise BillingError(
            "FEATURE_NOT_AVAILABLE",
            "This search depth is not available on your current plan.",
            status_code=403,
            details=details,
        )


def ensure_realtime_alerts_allowed(entitlements: ResolvedEntitlements) -> None:
    plan = entitlements.plan
    if plan is None or not plan.features.realtime_alerts:
        details = _base_error_details(entitlements)
        raise BillingError(
            "FEATURE_NOT_AVAILABLE",
            "Realtime alerts are not available on your current plan.",
            status_code=403,
            details=details,
        )


def ensure_realtime_interval_allowed(
    entitlements: ResolvedEntitlements,
    schedule_interval_minutes: int | None,
) -> None:
    plan = entitlements.plan
    if plan is None:
        ensure_not_billing_gated(entitlements)
        return

    interval = schedule_interval_minutes or 60
    if interval not in plan.realtime_interval_minutes:
        details = _base_error_details(entitlements)
        details["schedule_interval_minutes"] = interval
        details["allowed_realtime_intervals"] = list(plan.realtime_interval_minutes)
        raise BillingError(
            "FEATURE_NOT_AVAILABLE",
            "This realtime alert interval is not available on your current plan.",
            status_code=403,
            details=details,
        )


def ensure_quota_available(
    entitlements: ResolvedEntitlements,
    metric_key: UsageMetricKey,
    *,
    quantity: int = 1,
) -> None:
    metric = entitlements.usage.metrics[metric_key]
    if metric.limit > 0 and (metric.used + quantity) > metric.limit:
        details = _base_error_details(entitlements)
        details.update(
            {
                "metric_key": metric_key.value,
                "used": metric.used,
                "limit": metric.limit,
                "remaining": metric.remaining,
            }
        )
        raise BillingError(
            "QUOTA_EXCEEDED",
            "Current billing period quota has been exhausted.",
            status_code=403,
            details=details,
        )


def ensure_active_alert_capacity(
    db: Session,
    entitlements: ResolvedEntitlements,
    *,
    exclude_alert_id=None,
) -> None:
    plan = entitlements.plan
    if plan is None:
        ensure_not_billing_gated(entitlements)
        return
    active_count = count_active_alerts(db, entitlements.user.id, exclude_alert_id=exclude_alert_id)
    if active_count >= plan.limits.active_alerts:
        details = _base_error_details(entitlements)
        details.update(
            {
                "metric_key": UsageMetricKey.ACTIVE_ALERTS.value,
                "used": active_count,
                "limit": plan.limits.active_alerts,
                "remaining": max(plan.limits.active_alerts - active_count, 0),
            }
        )
        raise BillingError(
            "QUOTA_EXCEEDED",
            "Active alert limit reached for the current plan.",
            status_code=403,
            details=details,
        )


def enforce_search_request(
    db: Session,
    user: User,
    *,
    mode: str,
    sources: Iterable[str],
    time_range: str,
    result_limit: int,
    limit_per_source: int,
) -> ResolvedEntitlements:
    entitlements = resolve_entitlements_for_user(db, user)
    ensure_not_billing_gated(entitlements)
    ensure_search_mode_allowed(entitlements, mode)
    ensure_sources_allowed(entitlements, sources)
    ensure_search_time_range_allowed(entitlements, time_range)
    ensure_search_result_limit_allowed(entitlements, result_limit)
    ensure_limit_per_source(entitlements, limit_per_source)
    ensure_quota_available(entitlements, UsageMetricKey.SEARCH_REQUESTS)
    return entitlements


def enforce_reviews_request(
    db: Session,
    user: User,
    *,
    source: str,
) -> ResolvedEntitlements:
    entitlements = resolve_entitlements_for_user(db, user)
    ensure_not_billing_gated(entitlements)
    ensure_search_mode_allowed(entitlements, "review_mining")
    ensure_sources_allowed(entitlements, [source])
    ensure_quota_available(entitlements, UsageMetricKey.SEARCH_REQUESTS)
    return entitlements


def enforce_apps_search_request(
    db: Session,
    user: User,
    *,
    sources: Iterable[str],
) -> ResolvedEntitlements:
    entitlements = resolve_entitlements_for_user(db, user)
    ensure_not_billing_gated(entitlements)
    ensure_search_mode_allowed(entitlements, "review_mining")
    ensure_sources_allowed(entitlements, sources)
    return entitlements


def enforce_alert_write(
    db: Session,
    user: User,
    *,
    mode: str,
    sources: Iterable[str],
    frequency: str,
    schedule_interval_minutes: int | None,
    limit_per_source: int,
    exclude_alert_id=None,
    check_active_capacity: bool = True,
) -> ResolvedEntitlements:
    entitlements = resolve_entitlements_for_user(db, user)
    ensure_not_billing_gated(entitlements)
    ensure_search_mode_allowed(entitlements, mode)
    ensure_sources_allowed(entitlements, sources)
    ensure_limit_per_source(entitlements, limit_per_source)
    if frequency == "realtime":
        ensure_realtime_alerts_allowed(entitlements)
        ensure_realtime_interval_allowed(entitlements, schedule_interval_minutes)
    if check_active_capacity:
        ensure_active_alert_capacity(db, entitlements, exclude_alert_id=exclude_alert_id)
    return entitlements


def enforce_alert_execution(
    db: Session,
    user: User,
    *,
    mode: str,
    sources: Iterable[str],
    frequency: str,
    schedule_interval_minutes: int | None,
    limit_per_source: int,
) -> ResolvedEntitlements:
    entitlements = resolve_entitlements_for_user(db, user)
    ensure_not_billing_gated(entitlements)
    ensure_search_mode_allowed(entitlements, mode)
    ensure_sources_allowed(entitlements, sources)
    ensure_limit_per_source(entitlements, limit_per_source)
    if frequency == "realtime":
        ensure_realtime_alerts_allowed(entitlements)
        ensure_realtime_interval_allowed(entitlements, schedule_interval_minutes)
    ensure_quota_available(entitlements, UsageMetricKey.SEARCH_REQUESTS)
    ensure_quota_available(entitlements, UsageMetricKey.ALERT_RUNS)
    return entitlements
