"""Canonical billing plan catalog and related types."""

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import StrEnum
import os


class PlanSlug(StrEnum):
    BUILDER = "builder"
    PRO = "pro"


class BillingPeriod(StrEnum):
    MONTH = "month"
    YEAR = "year"


class SubscriptionStatus(StrEnum):
    NONE = "none"
    ACTIVE = "active"
    PAST_DUE = "past_due"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class UsageMetricKey(StrEnum):
    SEARCH_REQUESTS = "search_requests"
    ALERT_RUNS = "alert_runs"
    ACTIVE_ALERTS = "active_alerts"


class RoutePolicy(StrEnum):
    DIRECT = "direct"
    PROXY_PREFERRED = "proxy_preferred"
    PROXY_REQUIRED = "proxy_required"


YEARLY_DISCOUNT_PERCENT = 17
YEARLY_USAGE_MULTIPLIER = 12


@dataclass(frozen=True)
class FeatureFlags:
    realtime_alerts: bool
    review_mining: bool
    deep_search: bool
    advanced_sources: bool


@dataclass(frozen=True)
class PlanLimits:
    search_units_per_period: int
    active_alerts: int
    alert_runs_per_period: int
    max_limit_per_source: int
    history_retention_days: int


@dataclass(frozen=True)
class ProviderPlanMapping:
    lemonsqueezy_product_id: str | None
    lemonsqueezy_monthly_variant_id: str | None
    lemonsqueezy_yearly_variant_id: str | None


@dataclass(frozen=True)
class PlanDefinition:
    slug: PlanSlug
    display_name: str
    price_cents: int
    yearly_price_cents: int
    yearly_discount_percent: int
    billing_interval: str
    sources: tuple[str, ...]
    search_modes: tuple[str, ...]
    search_time_ranges: tuple[str, ...]
    search_result_limits: tuple[int, ...]
    realtime_interval_minutes: tuple[int, ...]
    delivery_channels: tuple[str, ...]
    limits: PlanLimits
    features: FeatureFlags
    provider_mapping: ProviderPlanMapping


_PROVIDER_STATUS_MAP: dict[str, SubscriptionStatus] = {
    "active": SubscriptionStatus.ACTIVE,
    "on_trial": SubscriptionStatus.ACTIVE,
    "past_due": SubscriptionStatus.PAST_DUE,
    "paused": SubscriptionStatus.PAST_DUE,
    "unpaid": SubscriptionStatus.PAST_DUE,
    "cancelled": SubscriptionStatus.CANCELLED,
    "expired": SubscriptionStatus.EXPIRED,
}


def _yearly_price_from_monthly(monthly_price_cents: int) -> int:
    return monthly_price_cents * 10


# Monthly plan specs. Yearly variants inherit the same features and concurrent limits,
# but search-unit and alert-run quotas scale to the yearly billing period.
_BASE_PLAN_CATALOG: dict[PlanSlug, PlanDefinition] = {
    PlanSlug.BUILDER: PlanDefinition(
        slug=PlanSlug.BUILDER,
        display_name="Builder",
        price_cents=3900,
        yearly_price_cents=_yearly_price_from_monthly(3900),
        yearly_discount_percent=YEARLY_DISCOUNT_PERCENT,
        billing_interval=BillingPeriod.MONTH.value,
        sources=("reddit", "hackernews", "producthunt"),
        search_modes=("keyword", "conversation"),
        search_time_ranges=("day", "week", "month"),
        search_result_limits=(50, 100),
        realtime_interval_minutes=(),
        delivery_channels=("email",),
        limits=PlanLimits(
            search_units_per_period=100,
            active_alerts=5,
            alert_runs_per_period=60,
            max_limit_per_source=100,
            history_retention_days=30,
        ),
        features=FeatureFlags(
            realtime_alerts=False,
            review_mining=False,
            deep_search=False,
            advanced_sources=False,
        ),
        provider_mapping=ProviderPlanMapping(
            lemonsqueezy_product_id=None,
            lemonsqueezy_monthly_variant_id=None,
            lemonsqueezy_yearly_variant_id=None,
        ),
    ),
    PlanSlug.PRO: PlanDefinition(
        slug=PlanSlug.PRO,
        display_name="Pro",
        price_cents=7900,
        yearly_price_cents=_yearly_price_from_monthly(7900),
        yearly_discount_percent=YEARLY_DISCOUNT_PERCENT,
        billing_interval=BillingPeriod.MONTH.value,
        sources=("reddit", "hackernews", "producthunt"),
        search_modes=("keyword", "conversation"),
        search_time_ranges=("day", "week", "month", "3months", "6months", "year", "all"),
        search_result_limits=(50, 100, 500),
        realtime_interval_minutes=(60, 180, 300, 420),
        delivery_channels=("email",),
        limits=PlanLimits(
            search_units_per_period=1000,
            active_alerts=10,
            alert_runs_per_period=240,
            max_limit_per_source=100,
            history_retention_days=90,
        ),
        features=FeatureFlags(
            realtime_alerts=True,
            review_mining=False,
            deep_search=True,
            advanced_sources=False,
        ),
        provider_mapping=ProviderPlanMapping(
            lemonsqueezy_product_id=None,
            lemonsqueezy_monthly_variant_id=None,
            lemonsqueezy_yearly_variant_id=None,
        ),
    ),
}


def _optional_env(key: str) -> str | None:
    value = os.getenv(key, "").strip()
    return value or None


def _provider_mapping_for_plan(slug: PlanSlug) -> ProviderPlanMapping:
    prefix = slug.value.upper()
    return ProviderPlanMapping(
        lemonsqueezy_product_id=_optional_env(f"LEMONSQUEEZY_{prefix}_PRODUCT_ID"),
        lemonsqueezy_monthly_variant_id=_optional_env(f"LEMONSQUEEZY_{prefix}_MONTHLY_VARIANT_ID")
        or _optional_env(f"LEMONSQUEEZY_{prefix}_VARIANT_ID"),
        lemonsqueezy_yearly_variant_id=_optional_env(f"LEMONSQUEEZY_{prefix}_YEARLY_VARIANT_ID"),
    )


def _limits_for_billing_period(limits: PlanLimits, billing_period: BillingPeriod) -> PlanLimits:
    if billing_period is BillingPeriod.MONTH:
        return limits
    return replace(
        limits,
        search_units_per_period=limits.search_units_per_period * YEARLY_USAGE_MULTIPLIER,
        alert_runs_per_period=limits.alert_runs_per_period * YEARLY_USAGE_MULTIPLIER,
    )


def variant_id_for_billing_period(
    provider_mapping: ProviderPlanMapping,
    billing_period: BillingPeriod | str | None,
) -> str | None:
    period = coerce_billing_period(billing_period)
    if period is BillingPeriod.YEAR:
        return provider_mapping.lemonsqueezy_yearly_variant_id
    return provider_mapping.lemonsqueezy_monthly_variant_id


def get_plan_catalog() -> dict[PlanSlug, PlanDefinition]:
    return {
        slug: replace(definition, provider_mapping=_provider_mapping_for_plan(slug))
        for slug, definition in _BASE_PLAN_CATALOG.items()
    }


def coerce_plan_slug(value: str | PlanSlug | None) -> PlanSlug | None:
    if isinstance(value, PlanSlug):
        return value
    if not isinstance(value, str):
        return None
    normalized = value.strip().lower()
    if not normalized:
        return None
    try:
        return PlanSlug(normalized)
    except ValueError:
        return None


def coerce_billing_period(value: str | BillingPeriod | None) -> BillingPeriod:
    if isinstance(value, BillingPeriod):
        return value
    if isinstance(value, str) and value.strip().lower() == BillingPeriod.YEAR.value:
        return BillingPeriod.YEAR
    return BillingPeriod.MONTH


def coerce_subscription_status(value: str | SubscriptionStatus | None) -> SubscriptionStatus:
    if isinstance(value, SubscriptionStatus):
        return value
    if not isinstance(value, str):
        return SubscriptionStatus.NONE
    normalized = value.strip().lower()
    if not normalized:
        return SubscriptionStatus.NONE
    return _PROVIDER_STATUS_MAP.get(normalized, SubscriptionStatus.NONE)


def coerce_provider_status(value: str | None) -> str | None:
    if not isinstance(value, str):
        return None
    normalized = value.strip().lower()
    return normalized or None


def get_plan_definition(
    plan_slug: str | PlanSlug | None,
    billing_period: str | BillingPeriod | None = BillingPeriod.MONTH,
) -> PlanDefinition | None:
    slug = coerce_plan_slug(plan_slug)
    if slug is None:
        return None

    definition = get_plan_catalog().get(slug)
    if definition is None:
        return None

    period = coerce_billing_period(billing_period)
    if period is BillingPeriod.MONTH:
        return definition

    return replace(
        definition,
        price_cents=definition.yearly_price_cents,
        billing_interval=BillingPeriod.YEAR.value,
        limits=_limits_for_billing_period(definition.limits, period),
    )


def plan_slug_for_variant_id(variant_id: str | None) -> PlanSlug | None:
    if not variant_id:
        return None
    for slug, definition in get_plan_catalog().items():
        if definition.provider_mapping.lemonsqueezy_monthly_variant_id == variant_id:
            return slug
        if definition.provider_mapping.lemonsqueezy_yearly_variant_id == variant_id:
            return slug
    return None


def billing_period_for_variant_id(variant_id: str | None) -> BillingPeriod | None:
    if not variant_id:
        return None
    for definition in get_plan_catalog().values():
        if definition.provider_mapping.lemonsqueezy_monthly_variant_id == variant_id:
            return BillingPeriod.MONTH
        if definition.provider_mapping.lemonsqueezy_yearly_variant_id == variant_id:
            return BillingPeriod.YEAR
    return None


def get_plan_definition_for_variant_id(
    variant_id: str | None,
    *,
    fallback_plan_slug: str | PlanSlug | None = None,
    fallback_billing_period: str | BillingPeriod | None = BillingPeriod.MONTH,
) -> PlanDefinition | None:
    plan_slug = plan_slug_for_variant_id(variant_id) or coerce_plan_slug(fallback_plan_slug)
    if plan_slug is None:
        return None
    billing_period = billing_period_for_variant_id(variant_id) or coerce_billing_period(
        fallback_billing_period
    )
    return get_plan_definition(plan_slug, billing_period)


def get_upgrade_plan_slug(plan_slug: str | PlanSlug | None) -> PlanSlug | None:
    slug = coerce_plan_slug(plan_slug)
    if slug is None:
        return PlanSlug.BUILDER
    if slug is PlanSlug.BUILDER:
        return PlanSlug.PRO
    return None


__all__ = [
    "BillingPeriod",
    "FeatureFlags",
    "PlanDefinition",
    "PlanLimits",
    "PlanSlug",
    "ProviderPlanMapping",
    "RoutePolicy",
    "SubscriptionStatus",
    "UsageMetricKey",
    "YEARLY_DISCOUNT_PERCENT",
    "coerce_billing_period",
    "coerce_plan_slug",
    "coerce_provider_status",
    "coerce_subscription_status",
    "get_upgrade_plan_slug",
    "get_plan_catalog",
    "get_plan_definition",
    "get_plan_definition_for_variant_id",
    "billing_period_for_variant_id",
    "plan_slug_for_variant_id",
    "variant_id_for_billing_period",
]
