"""
Slack Notifier

Sends alert summaries to Slack via webhook or bot token.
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


class SlackNotifier(BaseNotifier):
    """
    Slack notification via Web API or Incoming Webhooks.

    Configuration (environment variables):
    - SLACK_BOT_TOKEN: Bot token (fallback)
    - APP_URL: Base URL for "View all" links
    """

    def __init__(self):
        self.app_url = os.getenv("APP_URL", "https://mintmine.dev")
        self.fallback_bot_token = os.getenv("SLACK_BOT_TOKEN")

    def _build_blocks(self, alert: Alert, results: List[Dict]) -> list:
        """Build Block Kit blocks for the notification."""
        total = len(results)

        # Collect unique sources
        sources = []
        for r in results:
            src = r.get("source")
            if src and src not in sources:
                sources.append(src)
            if len(sources) >= 5:
                break

        blocks = []

        # Header
        blocks.append({
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"{total} new mention{'s' if total != 1 else ''} for {alert.name}",
            },
        })

        # Summary
        sources_str = ", ".join(sources) if sources else "none"
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*{total}* new results · Sources: {sources_str}",
            },
        })

        # Top 3 results
        top_results = results[:3]
        if top_results:
            blocks.append({"type": "divider"})
        for r in top_results:
            title = (r.get("title") or r.get("thread_title") or "Untitled").strip()
            if len(title) > 80:
                title = title[:77] + "..."

            source = r.get("source", "")
            engagement = r.get("engagement") or r.get("score") or ""
            context_parts = []
            if source:
                context_parts.append(source)
            if engagement:
                context_parts.append(str(engagement))

            blocks.append({
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*{title}*"},
            })

            if context_parts:
                blocks.append({
                    "type": "context",
                    "elements": [{"type": "mrkdwn", "text": " | ".join(context_parts)}],
                })

        # Actions
        alert_id = str(alert.id)
        pause_label = "Pause" if alert.enabled else "Resume"
        pause_action = "alert_pause" if alert.enabled else "alert_resume"
        actions = {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "View alert"},
                    "url": f"{self.app_url}/home/alerts/{alert_id}",
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": pause_label},
                    "action_id": f"{pause_action}:{alert_id}",
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Run again"},
                    "action_id": f"alert_run:{alert_id}",
                },
            ],
        }
        blocks.append(actions)

        return blocks

    async def format_message(self, alert: Alert, results: List[Dict]) -> Dict:
        total = len(results)
        header = f"*{total} new mentions* for *{alert.name}*"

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

        top_results = results[:3]
        if top_results:
            lines.append("")
            for idx, r in enumerate(top_results, start=1):
                title = (r.get("title") or r.get("thread_title") or "Untitled").strip()
                if len(title) > 80:
                    title = title[:77] + "..."
                lines.append(f"{idx}) {title}")

        lines.append("")
        lines.append(f"{self.app_url}/home/alerts/{alert.id}")

        return {
            "text": "\n".join(lines),
            "blocks": self._build_blocks(alert, results),
        }

    async def send(self, message: Dict, recipient: Any) -> str:
        """
        recipient can be:
        - SlackLink (preferred)
        - Incoming webhook URL (string)
        - Channel ID (string) with SLACK_BOT_TOKEN env
        """
        # Prefer webhook if available
        webhook_url = None
        channel_id = None
        bot_token = None

        if hasattr(recipient, "webhook_url"):
            webhook_url = getattr(recipient, "webhook_url", None)
            channel_id = getattr(recipient, "webhook_channel_id", None)
            bot_token = getattr(recipient, "bot_token", None)
        elif isinstance(recipient, str) and recipient.startswith("https://hooks.slack.com/"):
            webhook_url = recipient
        elif isinstance(recipient, str):
            channel_id = recipient
            bot_token = self.fallback_bot_token

        text = message.get("text", "")
        if not text:
            raise PermanentNotificationError("Slack message text is empty")

        blocks = message.get("blocks")

        async def _send_once() -> str:
            async with httpx.AsyncClient(timeout=15) as client:
                webhook_error = None
                if webhook_url:
                    try:
                        payload = {"text": text}
                        if blocks:
                            payload["blocks"] = blocks
                        resp = await client.post(webhook_url, json=payload)
                        body = (resp.text or "").strip()
                        if resp.status_code >= 400:
                            webhook_error = f"Webhook HTTP {resp.status_code}: {body}"
                            logger.warning(f"Slack webhook error: {webhook_error}")
                        elif body.lower() != "ok":
                            webhook_error = body or "webhook_error"
                            logger.warning(f"Slack webhook error: {webhook_error}")
                        else:
                            return "webhook"
                    except httpx.HTTPError as e:
                        webhook_error = f"Webhook request failed: {e}"
                        logger.warning(f"Slack webhook error: {webhook_error}")

                if not bot_token or not channel_id:
                    if webhook_error:
                        raise PermanentNotificationError(
                            f"Slack webhook failed and no bot fallback: {webhook_error}"
                        )
                    raise PermanentNotificationError("Slack recipient not configured")

                logger.info(f"Webhook failed ({webhook_error}), falling back to bot token")

                api_payload = {"channel": channel_id, "text": text}
                if blocks:
                    api_payload["blocks"] = blocks

                resp = await client.post(
                    "https://slack.com/api/chat.postMessage",
                    headers={"Authorization": f"Bearer {bot_token}"},
                    json=api_payload,
                )
                data = resp.json()
                if not data.get("ok"):
                    error = data.get("error") or "unknown_error"
                    if error in ("invalid_auth", "account_inactive", "not_authed"):
                        raise PermanentNotificationError(error)
                    if error == "not_in_channel":
                        raise PermanentNotificationError(error)
                    raise TransientNotificationError(error)

                return str(data.get("ts") or "slack")

        try:
            return await run_with_retry("slack.send_message", _send_once)
        except PermanentNotificationError:
            raise
        except Exception as e:
            logger.warning(f"Slack send failed: {e}")
            raise TransientNotificationError(str(e))

    def supports_retry(self) -> bool:
        return True
