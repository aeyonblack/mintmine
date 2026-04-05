"""
Email Notifier

Sends alert notifications via email using Resend.

Why Resend?
- Modern API, developer-friendly
- Better deliverability than SendGrid
- Simpler pricing
- Great docs and error handling

Email structure:
- Subject: "[MintMine] X new mentions for '{alert_name}' 🔔"
- Body: HTML template with top 3-5 results
- Includes: Sentiment summary, unsubscribe link, view all link

Template design:
- Mobile-responsive
- Plain text fallback
- Click tracking enabled
- Unsubscribe link required
"""

from app.services.alerts.notifiers.base import (
    BaseNotifier,
    TransientNotificationError,
    PermanentNotificationError,
)
from app.services.alerts.notifiers.delivery_guardrails import run_with_retry
from app.models.alert import Alert
from typing import Dict, List
import os
import logging
import asyncio
from datetime import datetime

logger = logging.getLogger(__name__)

# Import Resend (install with: pip install resend)
try:
    import resend

    RESEND_AVAILABLE = True
except ImportError:
    RESEND_AVAILABLE = False
    logger.warning("Resend not installed, email notifications will fail")


class EmailNotifier(BaseNotifier):
    """
    Email notification via Resend API.

    Configuration (environment variables):
    - RESEND_API_KEY: API key from resend.com/api-keys
    - ALERT_FROM_EMAIL: From email (e.g., alerts@mintmine.app)
    - APP_URL: Base URL for links (e.g., https://mintmine.app)
    """

    def __init__(self):
        """Initialize Resend client."""
        api_key = os.getenv("RESEND_API_KEY")
        if not api_key:
            raise ValueError("RESEND_API_KEY environment variable not set")

        if RESEND_AVAILABLE:
            resend.api_key = api_key
        else:
            raise ImportError("Resend package not installed")

        self.from_email = os.getenv("ALERT_FROM_EMAIL", "hi@mintmine.dev")
        self.app_url = os.getenv("APP_URL", "https://mintmine.dev")

    async def format_message(self, alert: Alert, results: List[Dict]) -> Dict:
        """
        Format results as HTML email.

        Returns:
            {
                "subject": Email subject line,
                "html": HTML body,
                "text": Plain text fallback
            }
        """
        # Compute sentiment summary
        sentiment_summary = self._compute_sentiment(results)

        # Top 3 mentions for email
        top_mentions = results[:3]

        # Build HTML content
        html_content = self._render_html_template(
            alert_name=alert.name,
            results=top_mentions,
            total_new=len(results),
            sentiment=sentiment_summary,
            view_all_url=f"{self.app_url}/home/alerts/{alert.id}",
            unsubscribe_url=f"{self.app_url}/api/alerts/{alert.id}/unsubscribe",
        )

        # Build plain text fallback
        text_content = self._render_text_template(
            alert_name=alert.name,
            results=top_mentions,
            total_new=len(results),
            view_all_url=f"{self.app_url}/home/alerts/{alert.id}",
        )

        return {
            "subject": f"[MintMine] {len(results)} new mentions for \"{alert.name}\" 🔔",
            "html": html_content,
            "text": text_content,
        }

    async def send(self, message: Dict, recipient: str) -> str:
        """
        Send email via Resend API.

        Args:
            message: Formatted message from format_message()
            recipient: User's email address

        Returns:
            Resend message ID

        Raises:
            TransientNotificationError: Network errors, rate limits
            PermanentNotificationError: Invalid email, blocked
        """
        async def _send_once() -> str:
            try:
                # Resend SDK call is sync; execute it in a worker thread.
                response = await asyncio.to_thread(
                    resend.Emails.send,
                    {
                        "from": self.from_email,
                        "to": recipient,
                        "subject": message["subject"],
                        "html": message["html"],
                        "text": message.get("text"),
                        "tags": [
                            {"name": "type", "value": "alert"},
                        ],
                    },
                )

                # Resend returns {"id": "message_id"}
                message_id = response.get("id")
                if not message_id:
                    raise TransientNotificationError("Resend did not return message ID")

                logger.info(f"Email sent successfully: {message_id} → {recipient}")
                return message_id
            except Exception as e:
                error_message = str(e)

                if any(
                    term in error_message.lower()
                    for term in ["network", "timeout", "connection", "rate limit"]
                ):
                    logger.warning(f"Transient email error: {error_message}")
                    raise TransientNotificationError(error_message)

                if any(
                    term in error_message.lower()
                    for term in ["invalid", "blocked", "bounced", "unsubscribed"]
                ):
                    logger.error(f"Permanent email error: {error_message}")
                    raise PermanentNotificationError(error_message)

                logger.warning(f"Unknown email error (treating as transient): {error_message}")
                raise TransientNotificationError(error_message)

        return await run_with_retry("email.send_message", _send_once)

    def supports_retry(self) -> bool:
        """Email delivery supports retry (transient failures common)."""
        return True

    def _compute_sentiment(self, results: List[Dict]) -> Dict:
        """
        Compute sentiment breakdown from results.

        Returns:
            {
                "positive": 0.58,
                "neutral": 0.25,
                "negative": 0.17
            }
        """
        sentiments = {"positive": 0, "neutral": 0, "negative": 0}

        for result in results:
            sentiment = result.get("sentiment", "neutral")
            if sentiment in sentiments:
                sentiments[sentiment] += 1

        total = len(results)
        if total == 0:
            return {"positive": 0, "neutral": 1.0, "negative": 0}

        return {k: v / total for k, v in sentiments.items()}

    def _render_html_template(
        self,
        alert_name: str,
        results: List[Dict],
        total_new: int,
        sentiment: Dict,
        view_all_url: str,
        unsubscribe_url: str,
    ) -> str:
        """
        Render HTML email template.

        Uses inline CSS for maximum email client compatibility.
        """
        # Build result HTML items
        result_items = []
        for i, result in enumerate(results, 1):
            result_html = f"""
            <div style="background: #f8f9fa; border-radius: 8px; padding: 16px; margin-bottom: 16px;">
                <h3 style="margin: 0 0 8px 0; font-size: 16px; font-weight: 600; color: #1a1a1a;">
                    {i}. {result.get('title', 'Untitled')}
                </h3>
                <p style="margin: 0 0 12px 0; font-size: 14px; color: #4a4a4a; line-height: 1.5;">
                    {result.get('content', '')[:200]}...
                </p>
                <div style="font-size: 12px; color: #888;">
                    👍 {result.get('engagement', {}).get('upvotes', 0)} upvotes •
                    💬 {result.get('engagement', {}).get('comments', 0)} comments •
                    📱 {result.get('source', 'Unknown').title()}
                </div>
                <a href="{result.get('url', '#')}"
                   style="display: inline-block; margin-top: 12px; color: #0066cc; text-decoration: none; font-weight: 500;">
                    Read full discussion →
                </a>
            </div>
            """
            result_items.append(result_html)

        # Sentiment bar
        sentiment_html = f"""
        <div style="margin: 24px 0;">
            <h4 style="font-size: 14px; color: #888; margin: 0 0 8px 0;">SENTIMENT BREAKDOWN</h4>
            <div style="display: flex; gap: 8px; font-size: 13px;">
                <span>😊 {int(sentiment['positive'] * 100)}% Positive</span>
                <span>😐 {int(sentiment['neutral'] * 100)}% Neutral</span>
                <span>😞 {int(sentiment['negative'] * 100)}% Negative</span>
            </div>
        </div>
        """

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>MintMine Alert</title>
        </head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 0; background-color: #ffffff;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <!-- Header -->
                <div style="text-align: center; padding: 20px 0; border-bottom: 1px solid #e0e0e0;">
                    <h1 style="margin: 0; font-size: 24px; color: #1a1a1a;">MintMine Alert</h1>
                    <p style="margin: 8px 0 0 0; font-size: 16px; color: #666;">
                        {alert_name}
                    </p>
                </div>

                <!-- Summary -->
                <div style="padding: 24px 0; border-bottom: 1px solid #e0e0e0;">
                    <h2 style="margin: 0 0 16px 0; font-size: 20px; color: #1a1a1a;">
                        🔥 Top Mentions (Past 24 hours)
                    </h2>
                    <p style="margin: 0; font-size: 14px; color: #666;">
                        {total_new} new mention{'s' if total_new != 1 else ''} found
                    </p>
                </div>

                <!-- Results -->
                <div style="padding: 24px 0;">
                    {''.join(result_items)}
                </div>

                <!-- Insights -->
                {sentiment_html}

                <!-- CTA -->
                <div style="text-align: center; padding: 24px 0; border-top: 1px solid #e0e0e0;">
                    <a href="{view_all_url}"
                       style="display: inline-block; padding: 12px 32px; background-color: #0066cc; color: #ffffff; text-decoration: none; border-radius: 6px; font-weight: 600; font-size: 14px;">
                        View All {total_new} Results →
                    </a>
                </div>

                <!-- Footer -->
                <div style="padding: 20px 0; text-align: center; font-size: 12px; color: #888;">
                    <p style="margin: 0 0 8px 0;">
                        Sent by MintMine
                    </p>
                    <p style="margin: 0;">
                        <a href="{unsubscribe_url}" style="color: #888; text-decoration: underline;">
                            Unsubscribe from this alert
                        </a>
                    </p>
                </div>
            </div>
        </body>
        </html>
        """

    def _render_text_template(
        self,
        alert_name: str,
        results: List[Dict],
        total_new: int,
        view_all_url: str,
    ) -> str:
        """
        Render plain text email fallback.
        """
        result_text = []
        for i, result in enumerate(results, 1):
            result_text.append(
                f"{i}. {result.get('title', 'Untitled')}\n"
                f"   {result.get('content', '')[:150]}...\n"
                f"   👍 {result.get('engagement', {}).get('upvotes', 0)} upvotes • "
                f"💬 {result.get('engagement', {}).get('comments', 0)} comments\n"
                f"   {result.get('url', '#')}\n"
            )

        return f"""
MintMine Alert: {alert_name}
{'=' * 50}

🔥 Top Mentions (Past 24 hours)
{total_new} new mention{'s' if total_new != 1 else ''} found

{''.join(result_text)}

View all results: {view_all_url}

---
Sent by MintMine
        """.strip()
