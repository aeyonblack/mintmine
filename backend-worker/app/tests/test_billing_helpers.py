from __future__ import annotations

from datetime import datetime

from app.models.billing import BillingSubscription
from app.routers.billing import _sanitize_internal_path
from app.services.billing.catalog import (
    BillingPeriod,
    SubscriptionStatus,
    billing_period_for_variant_id,
    coerce_provider_status,
    coerce_subscription_status,
    get_plan_definition,
    get_plan_definition_for_variant_id,
    get_upgrade_plan_slug,
    plan_slug_for_variant_id,
)
from app.services.billing.config import get_lemonsqueezy_config
from app.services.billing.entitlements import should_enforce_billing_gate
from app.services.billing.errors import BillingError
from app.services.billing.sync import (
    _resolve_next_period_end,
    build_webhook_event_id,
    extract_store_id,
    verify_store_id,
)
from app.services.billing.usage import resolve_period_bounds


def test_sanitize_internal_path_rejects_external_targets():
    assert _sanitize_internal_path("/settings/billing?checkout=start", fallback="/fallback") == (
        "/settings/billing?checkout=start"
    )
    assert _sanitize_internal_path("https://example.com", fallback="/fallback") == "/fallback"
    assert _sanitize_internal_path("//example.com", fallback="/fallback") == "/fallback"


def test_subscription_status_mapping_matches_provider_states():
    assert coerce_subscription_status("active") is SubscriptionStatus.ACTIVE
    assert coerce_subscription_status("on_trial") is SubscriptionStatus.ACTIVE
    assert coerce_subscription_status("past_due") is SubscriptionStatus.PAST_DUE
    assert coerce_subscription_status("paused") is SubscriptionStatus.PAST_DUE
    assert coerce_subscription_status("unpaid") is SubscriptionStatus.PAST_DUE
    assert coerce_subscription_status("cancelled") is SubscriptionStatus.CANCELLED
    assert coerce_subscription_status("expired") is SubscriptionStatus.EXPIRED
    assert coerce_provider_status(" ACTIVE ") == "active"
    assert get_upgrade_plan_slug(None).value == "builder"


def test_should_enforce_billing_gate_for_protected_prefixes():
    assert should_enforce_billing_gate("/api/search")
    assert should_enforce_billing_gate("/api/search/stream")
    assert should_enforce_billing_gate("/api/alerts/123")
    assert not should_enforce_billing_gate("/api/billing/summary")
    assert not should_enforce_billing_gate("/api/auth/me")


def test_build_webhook_event_id_is_stable_sha256_hash():
    payload = b'{"meta":{"event_name":"subscription_created"}}'
    first = build_webhook_event_id(payload)
    second = build_webhook_event_id(payload)

    assert first == second
    assert len(first) == 64


def test_verify_store_id_accepts_matching_store(monkeypatch):
    monkeypatch.setenv("LEMONSQUEEZY_API_KEY", "test-key")
    monkeypatch.setenv("LEMONSQUEEZY_STORE_ID", "264034")
    monkeypatch.setenv("LEMONSQUEEZY_WEBHOOK_SECRET", "secret")
    monkeypatch.setenv("APP_URL", "https://mintmine.dev")
    get_lemonsqueezy_config.cache_clear()

    payload = {
        "data": {
            "type": "subscriptions",
            "attributes": {"store_id": 264034},
        }
    }

    verify_store_id(payload)
    assert extract_store_id(payload) == "264034"


def test_verify_store_id_rejects_unexpected_store(monkeypatch):
    monkeypatch.setenv("LEMONSQUEEZY_API_KEY", "test-key")
    monkeypatch.setenv("LEMONSQUEEZY_STORE_ID", "264034")
    monkeypatch.setenv("LEMONSQUEEZY_WEBHOOK_SECRET", "secret")
    monkeypatch.setenv("APP_URL", "https://mintmine.dev")
    get_lemonsqueezy_config.cache_clear()

    payload = {
        "data": {
            "type": "subscriptions",
            "relationships": {
                "store": {"data": {"id": "999999"}},
            },
        }
    }

    try:
        verify_store_id(payload)
        assert False, "Expected BillingError for mismatched store ID"
    except BillingError as exc:
        assert exc.code == "BILLING_WEBHOOK_STORE_MISMATCH"


def test_variant_resolution_supports_monthly_and_yearly_ids(monkeypatch):
    monkeypatch.setenv("LEMONSQUEEZY_BUILDER_PRODUCT_ID", "builder-product")
    monkeypatch.setenv("LEMONSQUEEZY_BUILDER_MONTHLY_VARIANT_ID", "builder-monthly")
    monkeypatch.setenv("LEMONSQUEEZY_BUILDER_YEARLY_VARIANT_ID", "builder-yearly")

    assert plan_slug_for_variant_id("builder-monthly") is not None
    assert plan_slug_for_variant_id("builder-yearly") is not None
    assert billing_period_for_variant_id("builder-monthly") is BillingPeriod.MONTH
    assert billing_period_for_variant_id("builder-yearly") is BillingPeriod.YEAR

    yearly_plan = get_plan_definition_for_variant_id("builder-yearly")
    assert yearly_plan is not None
    assert yearly_plan.billing_interval == "year"


def test_resolve_period_bounds_uses_trial_end_when_period_end_missing():
    plan = get_plan_definition("builder")
    assert plan is not None

    subscription = BillingSubscription(
        plan_slug="builder",
        status="on_trial",
        current_period_start=datetime(2026, 4, 1, 12, 0, 0),
        current_period_end=None,
        trial_ends_at=datetime(2026, 4, 4, 12, 0, 0),
    )

    period_start, period_end = resolve_period_bounds(subscription, plan)

    assert period_start == datetime(2026, 4, 1, 12, 0, 0)
    assert period_end == datetime(2026, 4, 4, 12, 0, 0)


def test_successful_payment_rolls_period_end_forward_when_provider_payload_is_stale():
    plan = get_plan_definition("builder")
    assert plan is not None

    existing = BillingSubscription(
        plan_slug="builder",
        status="active",
        current_period_end=datetime(2026, 4, 3, 12, 0, 0),
    )

    next_period_end = _resolve_next_period_end(
        existing_subscription=existing,
        parsed_period_end=datetime(2026, 4, 3, 12, 0, 0),
        plan=plan,
        event_name="subscription_payment_success",
    )

    assert next_period_end == datetime(2026, 5, 3, 12, 0, 0)
