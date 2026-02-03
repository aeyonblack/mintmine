"""
Notification Channel Notifiers

This package contains channel-specific notification implementations.

Available notifiers:
- EmailNotifier: Email via Resend API
- (Future) TelegramNotifier: Telegram messages
- (Future) WhatsAppNotifier: WhatsApp via Twilio
"""

from app.services.alerts.notifiers.base import (
    BaseNotifier,
    NotificationError,
    TransientNotificationError,
    PermanentNotificationError,
)
from app.services.alerts.notifiers.factory import NotifierFactory
from app.services.alerts.notifiers.email import EmailNotifier

__all__ = [
    "BaseNotifier",
    "NotificationError",
    "TransientNotificationError",
    "PermanentNotificationError",
    "NotifierFactory",
    "EmailNotifier",
]
