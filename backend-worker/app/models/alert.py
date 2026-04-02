"""
Alert Models

Core models for Smart Alerts feature:
- Alert: User-created alert configuration
- AlertRun: History of alert executions
- NotificationDelivery: Tracking of notification sends

Design decisions:
- JSONB for filters: Flexible, no schema changes for new filter types
- ARRAY for sources/result_ids: PostgreSQL native, efficient
- UUID primary keys: Distributed systems friendly
- Indexes on next_run_at: Critical for scheduler performance
"""

from sqlalchemy import (
    Column, String, Boolean, ARRAY, DateTime, Integer, Text, ForeignKey, Index
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime, timedelta
import uuid
import pytz

from app.database import Base

SUPPORTED_REALTIME_INTERVAL_MINUTES = (60, 180, 300, 420)


def normalize_realtime_interval_minutes(value: int | None) -> int:
    try:
        interval = int(value) if value is not None else 60
    except (TypeError, ValueError):
        return 60
    if interval in SUPPORTED_REALTIME_INTERVAL_MINUTES:
        return interval
    return 60


class Alert(Base):
    """
    Alert configuration created by user.

    An alert monitors specific keywords/topics and sends notifications
    when new matching content is found.

    Lifecycle:
    1. User creates alert via API
    2. Scheduler checks if next_run_at <= now
    3. Executor runs search and deduplicates results
    4. Notifier sends to enabled channels
    5. next_run_at updated based on frequency
    """

    __tablename__ = "alerts"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Foreign keys
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    # Note: Assumes users table exists with id column

    # Alert configuration
    name = Column(String(255), nullable=False)
    query = Column(Text, nullable=False)
    sources = Column(ARRAY(String), nullable=False)  # ['reddit', 'hackernews']
    mode = Column(String(20), nullable=False, default="keyword")  # keyword | conversation

    # Filters stored as JSONB for flexibility
    # Example: {"sentiment": "negative", "min_engagement": 10, "subreddits": ["SaaS"]}
    filters = Column(JSONB, nullable=False, default={})

    # Scheduling
    frequency = Column(String(20), nullable=False)  # daily | weekly | realtime
    timezone = Column(String(50), nullable=False, default="UTC")
    schedule_hour = Column(Integer, nullable=False, default=9)
    schedule_minute = Column(Integer, nullable=False, default=0)
    schedule_weekday = Column(Integer, nullable=True)  # 0=Monday ... 6=Sunday (weekly only)
    schedule_interval_minutes = Column(Integer, nullable=False, default=60)  # realtime only
    next_run_at = Column(DateTime(timezone=True), nullable=False, index=True)

    # Status
    enabled = Column(Boolean, nullable=False, default=True)
    is_once_off = Column(Boolean, nullable=False, default=False)
    trigger_channel = Column(String(20), nullable=True)  # telegram | slack | discord | web

    # Notification channels
    email_enabled = Column(Boolean, nullable=False, default=True)
    telegram_enabled = Column(Boolean, nullable=False, default=False)
    whatsapp_enabled = Column(Boolean, nullable=False, default=False)
    slack_enabled = Column(Boolean, nullable=False, default=False)
    discord_enabled = Column(Boolean, nullable=False, default=False)

    # Deduplication: Store last 100 result IDs to prevent duplicate notifications
    last_result_ids = Column(ARRAY(String), nullable=False, default=[])

    # Tracking
    last_run_at = Column(DateTime(timezone=True), nullable=True)
    total_results_sent = Column(Integer, nullable=False, default=0)

    # Metadata
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    # Relationships
    runs = relationship("AlertRun", back_populates="alert", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("idx_alerts_enabled_next_run", "next_run_at", postgresql_where=(enabled == True)),
        Index("idx_alerts_user_enabled", "user_id", "enabled"),
    )

    def get_enabled_channels(self) -> list[str]:
        """
        Return list of enabled notification channels.

        Returns:
            Launch scope keeps delivery email-only even if legacy channel flags exist.
        """
        channels = []
        if self.email_enabled:
            channels.append("email")
        return channels

    def calculate_next_run(self) -> datetime:
        """
        Calculate next run time based on frequency and user timezone.

        Returns:
            Next run time in UTC

        Frequencies:
        - daily: Next occurrence at user's selected time
        - weekly: Next occurrence on selected weekday/time
        - realtime: next run based on the selected interval
        """
        user_tz = pytz.timezone(self.timezone)
        now = datetime.now(user_tz)
        hour = self.schedule_hour if self.schedule_hour is not None else 9
        minute = self.schedule_minute if self.schedule_minute is not None else 0

        if self.frequency == "daily":
            # Next occurrence at selected time
            next_run = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if next_run <= now:
                next_run = next_run + timedelta(days=1)
        elif self.frequency == "weekly":
            # Next selected weekday at selected time
            target_weekday = self.schedule_weekday if self.schedule_weekday is not None else 0
            days_ahead = (target_weekday - now.weekday()) % 7
            next_run = (now + timedelta(days=days_ahead)).replace(
                hour=hour, minute=minute, second=0, microsecond=0
            )
            if days_ahead == 0 and next_run <= now:
                next_run = next_run + timedelta(days=7)
        elif self.frequency == "realtime":
            interval = normalize_realtime_interval_minutes(self.schedule_interval_minutes)
            next_run = now + timedelta(minutes=interval)
        else:
            # Default: 1 day
            next_run = now + timedelta(days=1)

        # Convert to UTC for storage
        return next_run.astimezone(pytz.UTC).replace(tzinfo=None)

    @property
    def schedule_time(self) -> str:
        """Return schedule time as HH:MM (24h)."""
        hour = self.schedule_hour if self.schedule_hour is not None else 9
        minute = self.schedule_minute if self.schedule_minute is not None else 0
        return f"{hour:02d}:{minute:02d}"

    @property
    def schedule_day(self) -> str | None:
        """Return schedule weekday as lowercase name (weekly only)."""
        if self.schedule_weekday is None:
            return None
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        if 0 <= self.schedule_weekday < len(days):
            return days[self.schedule_weekday]
        return None

    def __repr__(self):
        return f"<Alert {self.id} '{self.name}' user={self.user_id} enabled={self.enabled}>"


class AlertRun(Base):
    """
    History of alert executions.

    Tracks every time an alert is executed, including:
    - How many results were found
    - How many were sent to user
    - Execution status and timing
    - Error details if failed

    Used for:
    - Debugging alert issues
    - Analytics (alert performance)
    - Deduplication (which results were already sent)
    """

    __tablename__ = "alert_runs"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Foreign keys
    alert_id = Column(
        UUID(as_uuid=True),
        ForeignKey("alerts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Execution results
    results_found = Column(Integer, nullable=False)
    results_sent = Column(Integer, nullable=False)
    results = Column(JSONB, nullable=True)  # Persisted NormalizedResult[] from the search

    # Status: success | no_results | error
    status = Column(String(20), nullable=False)
    error_message = Column(Text, nullable=True)

    # Performance metrics
    execution_time_ms = Column(Integer, nullable=True)

    # Timing
    started_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    alert = relationship("Alert", back_populates="runs")
    deliveries = relationship(
        "NotificationDelivery", back_populates="run", cascade="all, delete-orphan"
    )

    # Indexes
    __table_args__ = (
        Index("idx_alert_runs_alert_started", "alert_id", "started_at"),
        Index("idx_alert_runs_status", "status", postgresql_where=(status == "error")),
    )

    def __repr__(self):
        return (
            f"<AlertRun {self.id} alert={self.alert_id} "
            f"status={self.status} results={self.results_found}>"
        )


class NotificationDelivery(Base):
    """
    Tracking of notification deliveries across all channels.

    Each notification attempt is logged here for:
    - Delivery status tracking
    - Click/open tracking (email)
    - Retry tracking
    - Analytics (delivery rates by channel)

    Status flow:
    pending → sent → delivered → opened → clicked
                  ↓
                failed (with retry)
    """

    __tablename__ = "notification_deliveries"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Foreign keys
    alert_run_id = Column(
        UUID(as_uuid=True),
        ForeignKey("alert_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Channel: email | telegram | whatsapp | slack | discord
    channel = Column(String(20), nullable=False, index=True)

    # Status: pending | sent | delivered | opened | clicked | failed
    status = Column(String(20), nullable=False, index=True)

    # Provider-specific message ID (for tracking)
    # SendGrid: X-Message-Id header
    # Telegram: message_id
    # Twilio: SMSid
    provider_id = Column(String(255), nullable=True, index=True)

    # Error details if failed
    error_message = Column(Text, nullable=True)

    # Timing
    sent_at = Column(DateTime(timezone=True), nullable=True)
    delivered_at = Column(DateTime(timezone=True), nullable=True)
    opened_at = Column(DateTime(timezone=True), nullable=True)
    clicked_at = Column(DateTime(timezone=True), nullable=True)

    # Retry tracking
    retry_count = Column(Integer, nullable=False, default=0)

    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    # Relationships
    run = relationship("AlertRun", back_populates="deliveries")

    # Indexes
    __table_args__ = (
        Index("idx_deliveries_status_channel", "status", "channel"),
        Index("idx_deliveries_provider", "provider_id", postgresql_where=(provider_id.isnot(None))),
    )

    def __repr__(self):
        return (
            f"<NotificationDelivery {self.id} run={self.alert_run_id} "
            f"channel={self.channel} status={self.status}>"
        )
