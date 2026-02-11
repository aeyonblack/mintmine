"""
Engagement event model.

Stores product-usage and system-delivery events for user-facing Engagement analytics.
"""

from datetime import datetime
import uuid

from sqlalchemy import Column, DateTime, Index, String
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.database import Base


class EngagementEvent(Base):
    __tablename__ = "engagement_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    # Example: ui.page_view, alert.created, run.completed, notification.sent
    event_name = Column(String(80), nullable=False, index=True)

    # Source of event emission (web/system/telegram/discord/slack)
    source = Column(String(40), nullable=False, default="system", index=True)

    # Where the action happened (web/backend/telegram/discord/slack)
    platform = Column(String(30), nullable=False, default="backend", index=True)

    # Optional entity references for drilldown
    entity_type = Column(String(40), nullable=True, index=True)
    entity_id = Column(String(120), nullable=True, index=True)

    # Additional event payload
    metadata_json = Column("metadata", JSONB, nullable=False, default=dict)

    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, index=True)

    __table_args__ = (
        Index("idx_engagement_user_created", "user_id", "created_at"),
        Index("idx_engagement_event_created", "event_name", "created_at"),
        Index("idx_engagement_platform_created", "platform", "created_at"),
    )

    def __repr__(self):
        return (
            f"<EngagementEvent id={self.id} user={self.user_id} "
            f"event={self.event_name} source={self.source}>"
        )
