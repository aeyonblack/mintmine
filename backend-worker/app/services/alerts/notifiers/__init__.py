"""
Notification Channel Notifiers

This package contains channel-specific notification implementations.

Available notifiers:
- EmailNotifier: Email via Resend API
- TelegramNotifier: Telegram messages
- SlackNotifier: Slack messages
- DiscordNotifier: Discord messages
"""

from app.services.alerts.notifiers.base import (
    BaseNotifier,
    NotificationError,
    TransientNotificationError,
    PermanentNotificationError,
)
from app.services.alerts.notifiers.factory import NotifierFactory
from app.services.alerts.notifiers.email import EmailNotifier
from app.services.alerts.notifiers.discord import DiscordNotifier

__all__ = [
    "BaseNotifier",
    "NotificationError",
    "TransientNotificationError",
    "PermanentNotificationError",
    "NotifierFactory",
    "EmailNotifier",
    "DiscordNotifier",
]
