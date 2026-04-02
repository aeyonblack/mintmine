"""Periodic billing maintenance tasks."""

from __future__ import annotations

import logging

from app.celery_app import app
from app.database import SessionLocal
from app.models.billing import BillingSubscription
from app.services.billing.catalog import get_plan_definition
from app.services.billing.usage import ensure_usage_counters_for_subscription


logger = logging.getLogger(__name__)


@app.task(name="app.services.billing.tasks.audit_usage_counters")
def audit_usage_counters() -> int:
    db = SessionLocal()
    created_or_confirmed = 0
    try:
        subscriptions = (
            db.query(BillingSubscription)
            .filter(BillingSubscription.provider == "lemonsqueezy")
            .all()
        )
        for subscription in subscriptions:
            plan = get_plan_definition(subscription.plan_slug)
            created_or_confirmed += len(
                ensure_usage_counters_for_subscription(db, subscription, plan)
            )
        db.commit()
        logger.info("Billing usage audit completed for %s subscriptions", len(subscriptions))
        return created_or_confirmed
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
