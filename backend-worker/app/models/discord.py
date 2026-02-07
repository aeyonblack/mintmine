"""
Discord Link Model

Stores mapping between a MintMine user and a Discord guild/channel.
"""

from sqlalchemy import Column, String, Boolean, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

from app.database import Base


class DiscordLink(Base):
    __tablename__ = "discord_links"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)
    guild_id = Column(String(64), nullable=False, index=True)
    guild_name = Column(String(255), nullable=True)
    channel_id = Column(String(64), nullable=False, index=True)
    channel_name = Column(String(255), nullable=True)
    discord_user_id = Column(String(64), nullable=True)
    discord_username = Column(String(255), nullable=True)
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
        Index("idx_discord_links_guild", "guild_id"),
        Index("idx_discord_links_channel", "channel_id"),
    )

    def __repr__(self):
        return (
            f"<DiscordLink user={self.user_id} guild={self.guild_id} "
            f"channel={self.channel_id} active={self.is_active}>"
        )
