from __future__ import annotations

from datetime import datetime, timedelta
import uuid

from app.models.billing import BillingSubscription
from app.models.user import User
from app.services.billing.catalog import (
    BillingPeriod,
    PlanSlug,
    SubscriptionStatus,
    get_plan_definition,
)
from app.services.billing.state import resolve_billing_state, select_primary_subscription


def _make_user(*, onboarding_status: str = "completed", account_status: str = "active") -> User:
    return User(
        id=uuid.uuid4(),
        email="user@example.com",
        account_status=account_status,
        onboarding_status=onboarding_status,
        onboarding_step=3,
        onboarding_data={},
    )


def _make_subscription(
    *,
    plan_slug: str = "builder",
    status: str = "active",
    current_period_end: datetime | None = None,
    updated_at: datetime | None = None,
) -> BillingSubscription:
    now = datetime.utcnow()
    return BillingSubscription(
        id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        plan_slug=plan_slug,
        status=status,
        current_period_end=current_period_end or (now + timedelta(days=30)),
        updated_at=updated_at or now,
        created_at=now,
    )


def test_plan_catalog_contains_builder_and_pro_limits():
    builder = get_plan_definition(PlanSlug.BUILDER)
    builder_year = get_plan_definition(PlanSlug.BUILDER, BillingPeriod.YEAR)
    pro = get_plan_definition(PlanSlug.PRO)
    pro_year = get_plan_definition(PlanSlug.PRO, BillingPeriod.YEAR)

    assert builder is not None
    assert builder.price_cents == 3900
    assert builder.yearly_price_cents == 39000
    assert builder.limits.search_units_per_period == 100
    assert builder.limits.active_alerts == 5
    assert builder.limits.alert_runs_per_period == 60
    assert builder.limits.max_limit_per_source == 100
    assert builder.limits.history_retention_days == 30
    assert builder.features.review_mining is False

    assert pro is not None
    assert pro.price_cents == 7900
    assert pro.yearly_price_cents == 79000
    assert pro.limits.search_units_per_period == 1000
    assert pro.limits.active_alerts == 10
    assert pro.limits.alert_runs_per_period == 240
    assert pro.limits.max_limit_per_source == 100
    assert pro.limits.history_retention_days == 90
    assert pro.features.deep_search is True

    assert builder_year is not None
    assert builder_year.billing_interval == "year"
    assert builder_year.price_cents == 39000
    assert builder_year.limits.search_units_per_period == 1200
    assert builder_year.limits.alert_runs_per_period == 720

    assert pro_year is not None
    assert pro_year.billing_interval == "year"
    assert pro_year.price_cents == 79000
    assert pro_year.limits.search_units_per_period == 12000
    assert pro_year.limits.alert_runs_per_period == 2880


def test_billing_gate_required_when_onboarding_complete_without_subscription():
    user = _make_user(onboarding_status="completed")

    state = resolve_billing_state(user, None)

    assert state.plan_slug is None
    assert state.subscription_status is SubscriptionStatus.NONE
    assert state.billing_gate_required is True


def test_billing_gate_not_required_during_onboarding():
    user = _make_user(onboarding_status="pending")

    state = resolve_billing_state(user, None)

    assert state.subscription_status is SubscriptionStatus.NONE
    assert state.billing_gate_required is False


def test_active_subscription_unlocks_access():
    user = _make_user()
    subscription = _make_subscription(plan_slug="pro", status="active")

    state = resolve_billing_state(user, subscription)

    assert state.plan_slug is PlanSlug.PRO
    assert state.subscription_status is SubscriptionStatus.ACTIVE
    assert state.billing_gate_required is False


def test_elapsed_active_subscription_is_treated_as_expired():
    user = _make_user()
    now = datetime.utcnow()
    subscription = _make_subscription(
        plan_slug="builder",
        status="active",
        current_period_end=now - timedelta(days=1),
    )

    state = resolve_billing_state(user, subscription)

    assert state.plan_slug is PlanSlug.BUILDER
    assert state.subscription_status is SubscriptionStatus.EXPIRED
    assert state.billing_gate_required is True


def test_primary_subscription_prefers_active_over_expired_history():
    now = datetime.utcnow()
    expired = _make_subscription(
        plan_slug="builder",
        status="expired",
        current_period_end=now - timedelta(days=2),
        updated_at=now,
    )
    active = _make_subscription(
        plan_slug="pro",
        status="active",
        current_period_end=now + timedelta(days=28),
        updated_at=now - timedelta(hours=1),
    )

    primary = select_primary_subscription([expired, active])

    assert primary is active


def test_primary_subscription_prefers_current_active_over_lapsed_active_record():
    now = datetime.utcnow()
    lapsed_active = _make_subscription(
        plan_slug="builder",
        status="active",
        current_period_end=now - timedelta(days=1),
        updated_at=now,
    )
    current_active = _make_subscription(
        plan_slug="pro",
        status="active",
        current_period_end=now + timedelta(days=28),
        updated_at=now - timedelta(hours=1),
    )

    primary = select_primary_subscription([lapsed_active, current_active])

    assert primary is current_active
