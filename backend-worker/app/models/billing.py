"""Billing and entitlement persistence models."""

from __future__ import annotations

from datetime import datetime
import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class BillingCustomer(Base):
    __tablename__ = "billing_customers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    provider = Column(String(50), nullable=False, default="lemonsqueezy", index=True)
    provider_customer_id = Column(String(255), nullable=True, unique=True)
    provider_store_id = Column(String(255), nullable=True)
    email_snapshot = Column(String(320), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    user = relationship("User")

    __table_args__ = (
        UniqueConstraint("user_id", "provider", name="uq_billing_customers_user_provider"),
        Index("idx_billing_customers_provider_customer", "provider", "provider_customer_id"),
    )


class BillingSubscription(Base):
    __tablename__ = "subscriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    billing_customer_id = Column(
        UUID(as_uuid=True),
        ForeignKey("billing_customers.id", ondelete="SET NULL"),
        nullable=True,
    )
    provider = Column(String(50), nullable=False, default="lemonsqueezy", index=True)
    provider_subscription_id = Column(String(255), nullable=True, unique=True)
    provider_product_id = Column(String(255), nullable=True)
    provider_variant_id = Column(String(255), nullable=True)
    provider_order_id = Column(String(255), nullable=True)
    checkout_id = Column(String(255), nullable=True)
    plan_slug = Column(String(32), nullable=False)
    status = Column(String(32), nullable=False, default="active", index=True)
    cancel_at_period_end = Column(Boolean, nullable=False, default=False)
    current_period_start = Column(DateTime(timezone=True), nullable=True)
    current_period_end = Column(DateTime(timezone=True), nullable=True)
    trial_ends_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    user = relationship("User")
    billing_customer = relationship("BillingCustomer")

    __table_args__ = (
        Index("idx_subscriptions_user_status_period", "user_id", "status", "current_period_end"),
    )


class BillingEvent(Base):
    __tablename__ = "billing_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    subscription_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subscriptions.id", ondelete="SET NULL"),
        nullable=True,
    )
    provider = Column(String(50), nullable=False, default="lemonsqueezy", index=True)
    provider_event_id = Column(String(255), nullable=False)
    event_type = Column(String(100), nullable=False, index=True)
    processing_status = Column(String(32), nullable=False, default="pending", index=True)
    payload_json = Column(JSONB, nullable=False, default=dict)
    received_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    processed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    user = relationship("User")
    subscription = relationship("BillingSubscription")

    __table_args__ = (
        UniqueConstraint("provider", "provider_event_id", name="uq_billing_events_provider_event"),
        Index("idx_billing_events_processing", "provider", "processing_status", "received_at"),
    )


class BillingInvoice(Base):
    __tablename__ = "billing_invoices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    subscription_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subscriptions.id", ondelete="SET NULL"),
        nullable=True,
    )
    provider = Column(String(50), nullable=False, default="lemonsqueezy", index=True)
    provider_invoice_id = Column(String(255), nullable=False)
    provider_order_id = Column(String(255), nullable=True)
    provider_order_item_id = Column(String(255), nullable=True)
    currency = Column(String(16), nullable=False, default="USD")
    subtotal_cents = Column(Integer, nullable=False, default=0)
    total_cents = Column(Integer, nullable=False, default=0)
    status = Column(String(32), nullable=False, default="paid", index=True)
    invoice_url = Column(String(1024), nullable=True)
    due_at = Column(DateTime(timezone=True), nullable=True)
    paid_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    user = relationship("User")
    subscription = relationship("BillingSubscription")

    __table_args__ = (
        UniqueConstraint("provider", "provider_invoice_id", name="uq_billing_invoices_provider_invoice"),
        Index("idx_billing_invoices_user_created", "user_id", "created_at"),
    )


class UsageCounter(Base):
    __tablename__ = "usage_counters"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    subscription_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subscriptions.id", ondelete="SET NULL"),
        nullable=True,
    )
    metric_key = Column(String(64), nullable=False, index=True)
    period_start = Column(DateTime(timezone=True), nullable=False)
    period_end = Column(DateTime(timezone=True), nullable=False)
    quantity = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    user = relationship("User")
    subscription = relationship("BillingSubscription")

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "metric_key",
            "period_start",
            "period_end",
            name="uq_usage_counters_user_metric_period",
        ),
        Index("idx_usage_counters_user_metric", "user_id", "metric_key", "period_end"),
    )


class UsageEvent(Base):
    __tablename__ = "usage_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    subscription_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subscriptions.id", ondelete="SET NULL"),
        nullable=True,
    )
    metric_key = Column(String(64), nullable=False, index=True)
    event_name = Column(String(100), nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=1)
    plan_slug = Column(String(32), nullable=True)
    billing_interval = Column(String(16), nullable=True)
    metadata_json = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    user = relationship("User")
    subscription = relationship("BillingSubscription")

    __table_args__ = (
        Index("idx_usage_events_user_metric_created", "user_id", "metric_key", "created_at"),
        Index("idx_usage_events_subscription_created", "subscription_id", "created_at"),
    )


class FeatureOverride(Base):
    __tablename__ = "feature_overrides"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    feature_key = Column(String(64), nullable=False)
    enabled_override = Column(Boolean, nullable=True)
    integer_value = Column(Integer, nullable=True)
    string_value = Column(String(255), nullable=True)
    reason = Column(String(255), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    user = relationship("User")

    __table_args__ = (
        UniqueConstraint("user_id", "feature_key", name="uq_feature_overrides_user_feature"),
        Index("idx_feature_overrides_user_expires", "user_id", "expires_at"),
    )
