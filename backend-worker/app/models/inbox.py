"""
In-app Notification Model

Stores user-facing notifications that are rendered in the app Inbox.
"""

from datetime import datetime
import uuid

from sqlalchemy import Column, String, DateTime, Index, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.database import Base


class InAppNotification(Base):
    __tablename__ = "in_app_notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    # Examples: alert_run_completed, alert_run_failed, delivery_failed, channel_linked
    type = Column(String(64), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)

    # unread | read
    status = Column(String(20), nullable=False, default="unread", index=True)
    read_at = Column(DateTime(timezone=True), nullable=True)

    action_url = Column(Text, nullable=True)
    action_label = Column(String(80), nullable=True)
    # SQLAlchemy declarative reserves `metadata`; keep DB column name as `metadata`
    # but map it to a safe Python attribute.
    metadata_json = Column("metadata", JSONB, nullable=False, default=dict)

    # Optional key used by service-level dedupe windows
    dedupe_key = Column(String(255), nullable=True, index=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, index=True)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    __table_args__ = (
        Index("idx_inbox_user_status_created", "user_id", "status", "created_at"),
        Index("idx_inbox_user_type_created", "user_id", "type", "created_at"),
    )

    def __repr__(self):
        return (
            f"<InAppNotification id={self.id} user={self.user_id} "
            f"type={self.type} status={self.status}>"
        )
