"""
Discord Notifier

Sends alert summaries to Discord channels via bot token.
"""

from app.services.alerts.notifiers.base import (
    BaseNotifier,
    TransientNotificationError,
    PermanentNotificationError,
)
from app.services.alerts.notifiers.delivery_guardrails import run_with_retry
from app.models.alert import Alert
from typing import Dict, List, Any
import os
import logging
import httpx

logger = logging.getLogger(__name__)


class DiscordNotifier(BaseNotifier):
    """
    Discord notification via REST API.

    Configuration (environment variables):
    - DISCORD_BOT_TOKEN: Bot token
    - APP_URL: Base URL for "View all" links
    """

    def __init__(self):
        self.app_url = os.getenv("APP_URL", "https://mintmine.dev")
        self.bot_token = os.getenv("DISCORD_BOT_TOKEN")
        if not self.bot_token:
            raise ValueError("DISCORD_BOT_TOKEN environment variable not set")

    async def format_message(self, alert: Alert, results: List[Dict]) -> Dict:
        total = len(results)

        sources = []
        for result in results:
            source = result.get("source")
            if source and source not in sources:
                sources.append(source)
            if len(sources) >= 3:
                break

        lines = [f"**{total} new mentions** for **{alert.name}**"]

        if sources:
            lines.append(f"Top sources: {', '.join(sources)}")

        top_results = results[:3]
        if top_results:
            lines.append("")
            for idx, result in enumerate(top_results, start=1):
                title = (result.get("title") or result.get("thread_title") or "Untitled").strip()
                if len(title) > 80:
                    title = title[:77] + "..."
                lines.append(f"{idx}) {title}")

        lines.append("")
        lines.append(f"{self.app_url}/home/alerts/{alert.id}")

        content = "\n".join(lines)
        # Discord hard limit for message content
        if len(content) > 1900:
            content = content[:1897] + "..."

        return {"content": content}

    async def send(self, message: Dict, recipient: Any) -> str:
        channel_id = None

        if hasattr(recipient, "channel_id"):
            channel_id = getattr(recipient, "channel_id", None)
        elif isinstance(recipient, str):
            channel_id = recipient

        content = message.get("content")
        if not channel_id:
            raise PermanentNotificationError("Discord channel not configured")
        if not content:
            raise PermanentNotificationError("Discord message content is empty")

        endpoint = f"https://discord.com/api/v10/channels/{channel_id}/messages"

        async def _send_once() -> str:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.post(
                    endpoint,
                    headers={
                        "Authorization": f"Bot {self.bot_token}",
                        "Content-Type": "application/json",
                    },
                    json={"content": content},
                )

                if resp.status_code in (401, 403, 404):
                    raise PermanentNotificationError(resp.text)
                if resp.status_code == 429 or resp.status_code >= 500:
                    raise TransientNotificationError(resp.text)
                if resp.status_code >= 400:
                    raise TransientNotificationError(resp.text)

                data = resp.json()
                return str(data.get("id") or "discord")

        try:
            return await run_with_retry("discord.send_message", _send_once)
        except PermanentNotificationError:
            raise
        except Exception as e:
            logger.warning(f"Discord send failed: {e}")
            raise TransientNotificationError(str(e))

    def supports_retry(self) -> bool:
        return True
