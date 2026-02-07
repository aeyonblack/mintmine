"""
Notifier Factory

Factory pattern for creating channel-specific notifiers.

Design:
- Single factory method: get_notifier(channel_name)
- Returns appropriate notifier instance
- Handles initialization errors gracefully
- Easy to add new channels (just add to registry)

Example:
    notifier = NotifierFactory.get_notifier("email")
    message = await notifier.format_message(alert, results)
    delivery_id = await notifier.send(message, recipient)

Adding a new channel:
1. Create XyzNotifier class (inherit BaseNotifier)
2. Add to NOTIFIER_REGISTRY below
3. Done!
"""

from app.services.alerts.notifiers.base import BaseNotifier
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class NotifierFactory:
    """
    Factory for creating notification channel instances.

    Singleton pattern: Notifiers are expensive to initialize
    (API keys, connections), so we cache instances.
    """

    _instances = {}  # Cache notifier instances

    @classmethod
    def get_notifier(cls, channel: str) -> Optional[BaseNotifier]:
        """
        Get notifier instance for channel.

        Args:
            channel: Channel name (e.g., "email", "telegram", "whatsapp")

        Returns:
            BaseNotifier instance, or None if channel not supported

        Example:
            notifier = NotifierFactory.get_notifier("email")
            if notifier:
                await notifier.send(message, recipient)
        """
        # Check cache first
        if channel in cls._instances:
            return cls._instances[channel]

        # Create new instance
        try:
            notifier = cls._create_notifier(channel)
            if notifier:
                cls._instances[channel] = notifier
                logger.info(f"Initialized {channel} notifier")
            return notifier

        except Exception as e:
            logger.error(f"Failed to initialize {channel} notifier: {e}")
            return None

    @classmethod
    def _create_notifier(cls, channel: str) -> Optional[BaseNotifier]:
        """
        Create notifier instance based on channel name.

        This is where you register new channels.
        """
        if channel == "email":
            from app.services.alerts.notifiers.email import EmailNotifier

            return EmailNotifier()

        elif channel == "telegram":
            from app.services.alerts.notifiers.telegram import TelegramNotifier

            return TelegramNotifier()

        elif channel == "slack":
            from app.services.alerts.notifiers.slack import SlackNotifier

            return SlackNotifier()

        elif channel == "discord":
            from app.services.alerts.notifiers.discord import DiscordNotifier

            return DiscordNotifier()
        #
        # elif channel == "whatsapp":
        #     from app.services.alerts.notifiers.whatsapp import WhatsAppNotifier
        #     return WhatsAppNotifier()

        else:
            logger.warning(f"Unknown notification channel: {channel}")
            return None

    @classmethod
    def get_supported_channels(cls) -> list[str]:
        """
        Get list of supported notification channels.

        Returns:
            List of channel names (e.g., ["email", "telegram"])

        Used for:
        - API validation (ensure user selects valid channel)
        - UI dropdown options
        - Health checks
        """
        return ["email", "telegram", "slack", "discord"]  # Add more as we implement them

    @classmethod
    def clear_cache(cls):
        """
        Clear notifier instance cache.

        Useful for:
        - Testing (reset state between tests)
        - Config changes (force re-initialization)
        - Memory cleanup
        """
        cls._instances.clear()
        logger.info("Cleared notifier cache")
