"""
Telegram Notifier

Sends alert summaries via Telegram Bot API.
"""

from app.services.alerts.notifiers.base import (
    BaseNotifier,
    TransientNotificationError,
    PermanentNotificationError,
)
from app.services.alerts.notifiers.delivery_guardrails import run_with_retry
from app.models.alert import Alert
from app.services.telegram.client import TelegramClient
from typing import Dict, List
import logging
import os
import httpx
import html

logger = logging.getLogger(__name__)


class TelegramNotifier(BaseNotifier):
    """
    Telegram notification via Bot API.

    Configuration (environment variables):
    - TELEGRAM_BOT_TOKEN: Bot token from BotFather
    - APP_URL: Base URL for "View all" links
    """

    def __init__(self):
        self.client = TelegramClient()
        self.app_url = os.getenv("APP_URL", "https://mintmine.dev")

    async def format_message(self, alert: Alert, results: List[Dict]) -> Dict:
        """
        Build a compact summary message for Telegram.
        """
        total = len(results)
        safe_name = html.escape(alert.name)
        header = f"<b>{total} new mentions</b> for \"<b>{safe_name}</b>\""

        sources = []
        for r in results:
            src = r.get("source")
            if src and src not in sources:
                sources.append(src)
            if len(sources) >= 3:
                break

        lines = [header]

        if sources:
            lines.append(f"Top sources: {', '.join(sources)}")

        # Top 3 results (titles only to keep short)
        top_results = results[:3]
        if top_results:
            lines.append("")
            for idx, r in enumerate(top_results, start=1):
                title = (r.get("title") or r.get("thread_title") or "Untitled").strip()
                if len(title) > 80:
                    title = title[:77] + "..."
                lines.append(f"{idx}) {html.escape(title)}")

        text = "\n".join(lines)

        return {
            "text": text,
            "parse_mode": "HTML",
            "reply_markup": {
                "inline_keyboard": [
                    [
                        {
                            "text": "View all mentions",
                            "url": f"{self.app_url}/home/alerts/{alert.id}",
                        }
                    ]
                ]
            },
        }

    async def send(self, message: Dict, recipient: str) -> str:
        """
        Send message via Telegram Bot API.
        """
        async def _send_once() -> str:
            try:
                resp = await self.client.send_message(
                    chat_id=recipient,
                    text=message["text"],
                    parse_mode=message.get("parse_mode"),
                    reply_markup=message.get("reply_markup"),
                    disable_web_page_preview=True,
                )
            except httpx.HTTPStatusError as e:
                status = e.response.status_code
                body = e.response.text
                if status == 400 and any(
                    term in body.lower() for term in ["chat", "blocked", "forbidden"]
                ):
                    raise PermanentNotificationError(body)
                if status in (401, 403):
                    raise PermanentNotificationError(body)
                if status == 429 or status >= 500:
                    raise TransientNotificationError(body)
                raise TransientNotificationError(body)

            if not resp.get("ok"):
                error_blob = str(resp)
                if any(term in error_blob.lower() for term in ["chat not found", "blocked"]):
                    raise PermanentNotificationError(error_blob)
                raise TransientNotificationError(error_blob)

            # Telegram returns result.message_id
            return str(resp.get("result", {}).get("message_id"))

        try:
            return await run_with_retry("telegram.send_message", _send_once)
        except PermanentNotificationError:
            raise
        except Exception as e:
            logger.warning(f"Telegram send failed: {e}")
            raise TransientNotificationError(str(e))

    def supports_retry(self) -> bool:
        return True
