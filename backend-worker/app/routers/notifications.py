"""
Notification Channel Status

Returns connection status for user-specific channels (telegram, whatsapp).
"""

from fastapi import APIRouter
from sqlalchemy.orm import Session
import os
import uuid

from app.database import SessionLocal
from app.services.telegram.links import get_active_link_by_user_id as get_telegram_link
from app.services.slack.links import get_active_link_by_user_id as get_slack_link

router = APIRouter(prefix="/api/notifications", tags=["notifications"])

DEFAULT_USER_ID = uuid.UUID("00000000-0000-0000-0000-000000000000")


def _get_db() -> Session:
    return SessionLocal()


@router.get("/status")
def get_channel_status():
    db = _get_db()
    try:
        telegram_link = get_telegram_link(db, DEFAULT_USER_ID)
        slack_link = get_slack_link(db, DEFAULT_USER_ID)
    finally:
        db.close()

    telegram_username = os.getenv("TELEGRAM_BOT_USERNAME")
    telegram_connect_url = os.getenv("TELEGRAM_CONNECT_URL")
    if not telegram_connect_url and telegram_username:
        telegram_connect_url = f"https://t.me/{telegram_username}"

    whatsapp_connect_url = os.getenv("WHATSAPP_CONNECT_URL")
    whatsapp_connected = bool(os.getenv("ALERT_WHATSAPP_NUMBER"))

    slack_connect_url = os.getenv("SLACK_CONNECT_URL") or "/api/slack/connect"

    return {
        "telegram": {
            "connected": telegram_link is not None,
            "connect_url": telegram_connect_url,
        },
        "whatsapp": {
            "connected": whatsapp_connected,
            "connect_url": whatsapp_connect_url,
        },
        "slack": {
            "connected": slack_link is not None,
            "connect_url": slack_connect_url,
        },
    }
