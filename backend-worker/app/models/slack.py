"""
Slack Link Model

Stores mapping between a MintMine user and a Slack workspace/channel.
"""

from sqlalchemy import Column, String, Boolean, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID, TEXT
from datetime import datetime
import uuid

from app.database import Base


class SlackLink(Base):
    __tablename__ = "slack_links"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)
    team_id = Column(String(64), nullable=True)
    team_name = Column(String(255), nullable=True)
    bot_token = Column(TEXT, nullable=True)
    webhook_url = Column(TEXT, nullable=True)
    webhook_channel = Column(String(255), nullable=True)
    webhook_channel_id = Column(String(64), nullable=True)
    webhook_configuration_url = Column(TEXT, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    linked_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    __table_args__ = (
        Index("idx_slack_links_team", "team_id"),
    )

    def __repr__(self):
        return f"<SlackLink user={self.user_id} team={self.team_id} active={self.is_active}>"
