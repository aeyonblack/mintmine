"""
Telegram Link Model

Stores a mapping between a MintMine user and a Telegram chat.
Used for delivering Telegram alerts and enabling command routing.
"""

from sqlalchemy import Column, String, Boolean, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

from app.database import Base


class TelegramLink(Base):
    __tablename__ = "telegram_links"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)
    chat_id = Column(String(64), nullable=False)
    chat_type = Column(String(32), nullable=True)
    username = Column(String(255), nullable=True)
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
        Index("idx_telegram_links_chat_id", "chat_id"),
    )

    def __repr__(self):
        return f"<TelegramLink user={self.user_id} chat_id={self.chat_id} active={self.is_active}>"
