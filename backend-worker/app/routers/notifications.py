"""
Notification Channel Status

Returns connection status for user-specific channels (telegram, whatsapp, slack, discord).
"""

from fastapi import APIRouter, Request
from sqlalchemy.orm import Session
import os

from app.database import SessionLocal
from app.lib.user_context import resolve_user_context
from app.services.telegram.links import get_active_link_by_user_id as get_telegram_link
from app.services.slack.links import get_active_link_by_user_id as get_slack_link
from app.services.discord.links import get_active_link_by_user_id as get_discord_link
from app.lib.public_url import build_public_url

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


def _get_db() -> Session:
    return SessionLocal()


def _resolve_connect_url(path: str, explicit_url: str | None = None) -> str:
    """Resolve public connect URLs with sane fallback for local dev."""
    resolved = build_public_url(path=path, explicit_url=explicit_url)
    if resolved:
        return resolved
    return path


@router.get("/status")
def get_channel_status(request: Request):
    user_ctx = resolve_user_context(request)
    db = _get_db()
    try:
        telegram_link = get_telegram_link(db, user_ctx.user_id)
        slack_link = get_slack_link(db, user_ctx.user_id)
        discord_link = get_discord_link(db, user_ctx.user_id)
    finally:
        db.close()

    telegram_username = os.getenv("TELEGRAM_BOT_USERNAME")
    telegram_connect_url = os.getenv("TELEGRAM_CONNECT_URL")
    if not telegram_connect_url and telegram_username:
        telegram_connect_url = f"https://t.me/{telegram_username}"

    whatsapp_connect_url = os.getenv("WHATSAPP_CONNECT_URL")
    whatsapp_connected = bool(os.getenv("ALERT_WHATSAPP_NUMBER"))

    slack_connect_path = os.getenv("SLACK_CONNECT_PATH", "/api/slack/connect")
    slack_connect_url = _resolve_connect_url(
        path=slack_connect_path,
        explicit_url=os.getenv("SLACK_CONNECT_URL"),  # legacy
    )
    discord_connect_path = os.getenv("DISCORD_CONNECT_PATH", "/api/discord/connect")
    discord_connect_url = _resolve_connect_url(
        path=discord_connect_path,
        explicit_url=os.getenv("DISCORD_CONNECT_URL"),  # legacy
    )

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
        "discord": {
            "connected": discord_link is not None,
            "connect_url": discord_connect_url,
            "guild_id": discord_link.guild_id if discord_link else None,
            "guild_name": discord_link.guild_name if discord_link else None,
            "channel_id": discord_link.channel_id if discord_link else None,
            "channel_name": discord_link.channel_name if discord_link else None,
        },
    }
