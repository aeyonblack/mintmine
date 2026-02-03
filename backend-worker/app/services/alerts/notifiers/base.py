"""
Base Notifier

Abstract base class for notification channels using Strategy Pattern.

Design:
- Each channel implements BaseNotifier interface
- format_message(): Convert results to channel-specific format
- send(): Deliver message via channel API
- supports_retry(): Whether channel supports automatic retry

Adding a new channel:
1. Create notifier class (inherit BaseNotifier)
2. Implement format_message and send methods
3. Register in NotifierFactory
4. Done! No other changes needed.

This pattern ensures:
- Clean separation of concerns
- Easy to add new channels
- Testable (can mock notifiers)
- Type-safe with abstract methods
"""

from abc import ABC, abstractmethod
from typing import Dict, List
from app.models.alert import Alert


class NotificationError(Exception):
    """
    Base exception for notification delivery failures.

    Subtypes:
    - TransientError: Network issues, rate limits (should retry)
    - PermanentError: Invalid config, bad recipient (don't retry)
    """

    pass


class TransientNotificationError(NotificationError):
    """Temporary failure that should be retried."""

    pass


class PermanentNotificationError(NotificationError):
    """Permanent failure that should not be retried."""

    pass


class BaseNotifier(ABC):
    """
    Abstract base class for notification channels.

    All notifiers must implement:
    - format_message(): Convert results to channel-specific format
    - send(): Deliver message via channel API
    - supports_retry(): Whether channel supports automatic retry

    Example implementation:
        class EmailNotifier(BaseNotifier):
            async def format_message(self, alert, results):
                return {
                    "subject": f"Alert: {alert.name}",
                    "body": self._render_template(results)
                }

            async def send(self, message, recipient):
                response = await email_api.send(
                    to=recipient,
                    subject=message["subject"],
                    html=message["body"]
                )
                return response.id

            def supports_retry(self):
                return True
    """

    @abstractmethod
    async def format_message(self, alert: Alert, results: List[Dict]) -> Dict:
        """
        Format search results for this channel.

        Args:
            alert: Alert configuration
            results: List of search results to include in notification

        Returns:
            Channel-specific message payload

        Example return for email:
            {
                "subject": "5 new mentions for 'SaaS tools'",
                "html": "<html>...</html>",
                "text": "Plain text version..."
            }

        Example return for Telegram:
            {
                "text": "🔔 New mention: ...",
                "parse_mode": "HTML",
                "reply_markup": {...}  # Inline buttons
            }
        """
        pass

    @abstractmethod
    async def send(self, message: Dict, recipient: str) -> str:
        """
        Send message via channel API.

        Args:
            message: Formatted message payload from format_message()
            recipient: Channel-specific recipient identifier
                      - Email: email address
                      - Telegram: chat_id
                      - WhatsApp: phone number

        Returns:
            Delivery ID from channel provider (for tracking)

        Raises:
            TransientNotificationError: Temporary failure (network, rate limit)
            PermanentNotificationError: Permanent failure (invalid recipient)

        Implementation should:
        - Handle API errors gracefully
        - Classify errors as transient or permanent
        - Return provider's message ID for tracking
        """
        pass

    @abstractmethod
    def supports_retry(self) -> bool:
        """
        Whether this channel supports automatic retry.

        Returns:
            True if Celery should retry on failure
            False if failures should not be retried

        Guidance:
        - Email: True (transient failures common)
        - SMS: True (network issues common)
        - Telegram: True (bot API can be flaky)
        - Webhook: False (user's endpoint, don't spam)
        """
        pass

    def get_channel_name(self) -> str:
        """
        Get channel identifier (e.g., 'email', 'telegram').

        Default implementation uses class name.
        Override if needed.
        """
        return self.__class__.__name__.replace("Notifier", "").lower()
