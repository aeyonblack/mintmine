"""
Helpers for managing Telegram chat links.
"""

from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.telegram import TelegramLink


def get_active_link_by_chat_id(db: Session, chat_id: str) -> Optional[TelegramLink]:
    return (
        db.query(TelegramLink)
        .filter(TelegramLink.chat_id == chat_id, TelegramLink.is_active == True)
        .first()
    )


def get_active_link_by_user_id(db: Session, user_id) -> Optional[TelegramLink]:
    return (
        db.query(TelegramLink)
        .filter(TelegramLink.user_id == user_id, TelegramLink.is_active == True)
        .first()
    )


def upsert_link(
    db: Session,
    user_id,
    chat_id: str,
    chat_type: Optional[str] = None,
    username: Optional[str] = None,
) -> TelegramLink:
    link = db.query(TelegramLink).filter(TelegramLink.user_id == user_id).first()
    if link:
        link.chat_id = chat_id
        link.chat_type = chat_type
        link.username = username
        link.is_active = True
        link.linked_at = datetime.utcnow()
    else:
        link = TelegramLink(
            user_id=user_id,
            chat_id=chat_id,
            chat_type=chat_type,
            username=username,
            is_active=True,
            linked_at=datetime.utcnow(),
        )
        db.add(link)

    db.commit()
    return link
