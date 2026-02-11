"""
Notification Task

Celery task for sending notifications via channels.

Flow:
1. Load alert and run details
2. Get notifier for channel (via factory)
3. Format message for channel
4. Send message to recipient
5. Record delivery status in database

Design:
- One task per channel (parallel delivery)
- Retry on transient failures (3 attempts)
- Track delivery in NotificationDelivery table
- Handle both transient and permanent errors gracefully

Example task flow:
    execute_alert(alert_id)
    → enqueues send_notification.delay(alert_id, run_id, "email", results)
    → formats email via EmailNotifier
    → sends via Resend API
    → records delivery status
"""

from app.celery_app import app
from app.database import SessionLocal
from app.models.alert import Alert, AlertRun, NotificationDelivery
from app.services.alerts.notifiers.factory import NotifierFactory
from app.services.alerts.notifiers.base import (
    TransientNotificationError,
    PermanentNotificationError,
)
from app.services.engagement.events import record_event_safe
from app.services.inbox.service import create_notification
from datetime import datetime
from typing import List, Dict
import logging
import uuid
import asyncio

logger = logging.getLogger(__name__)


@app.task(
    name="app.services.alerts.notifier.send_notification",
    bind=True,
    max_retries=3,
    default_retry_delay=300,  # 5 minutes
)
def send_notification(
    self,
    alert_id: str,
    run_id: str,
    channel: str,
    results: List[Dict],
):
    """
    Send notification via specified channel.

    Args:
        alert_id: UUID of alert
        run_id: UUID of alert run
        channel: Channel name (e.g., "email", "telegram")
        results: List of search results to include

    Returns:
        Delivery ID if successful, None if failed

    Retry strategy:
    - TransientError: Retry 3 times with 5-minute delay
    - PermanentError: Don't retry, mark as failed
    - Unknown error: Retry (conservative approach)

    This task is called by execute_alert after search completes.
    """
    # Run async logic in sync Celery task
    return asyncio.run(_send_notification_async(self, alert_id, run_id, channel, results))


async def _send_notification_async(
    celery_task,
    alert_id: str,
    run_id: str,
    channel: str,
    results: List[Dict],
):
    """
    Async implementation of notification sending.

    Separated from Celery task to allow async/await operations.
    """
    db = SessionLocal()
    delivery_id = str(uuid.uuid4())
    correlation = (
        f"alert_id={alert_id} run_id={run_id} channel={channel} platform={channel}"
    )

    try:
        # 1. Load alert configuration
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            logger.error("%s Alert not found", correlation)
            return None

        # 2. Load alert run
        run = db.query(AlertRun).filter(AlertRun.id == run_id).first()
        if not run:
            logger.error("%s AlertRun not found", correlation)
            return None

        # 3. Get recipient based on channel
        recipient = _get_recipient(alert, channel)
        if not recipient:
            logger.warning("%s No recipient configured", correlation)
            _record_delivery_failure(
                db, delivery_id, alert_id, run_id, channel, "No recipient configured"
            )
            return None

        # 4. Get notifier for channel
        notifier = NotifierFactory.get_notifier(channel)
        if not notifier:
            logger.error("%s Notifier not available", correlation)
            _record_delivery_failure(
                db, delivery_id, alert_id, run_id, channel, "Notifier not available"
            )
            return None

        logger.info("%s Sending notification to recipient=%s", correlation, recipient)

        # 5. Format message
        try:
            message = await notifier.format_message(alert, results)
        except Exception as e:
            logger.error("%s Failed to format message: %s", correlation, e)
            _record_delivery_failure(
                db, delivery_id, alert_id, run_id, channel, f"Format error: {str(e)}"
            )
            return None

        # 6. Send message
        try:
            provider_message_id = await notifier.send(message, recipient)

            # 7. Record successful delivery
            delivery = NotificationDelivery(
                id=uuid.UUID(delivery_id),
                alert_run_id=uuid.UUID(run_id),
                channel=channel,
                status="sent",
                provider_id=provider_message_id,
                sent_at=datetime.utcnow(),
            )
            db.add(delivery)
            db.commit()

            logger.info(
                "%s Notification sent successfully recipient=%s delivery_id=%s provider_id=%s",
                correlation,
                recipient,
                delivery_id,
                provider_message_id,
            )
            record_event_safe(
                db,
                user_id=alert.user_id,
                event_name="notification.sent",
                source="system",
                platform=channel,
                entity_type="alert_run",
                entity_id=run_id,
                metadata={
                    "alert_id": alert_id,
                    "channel": channel,
                    "delivery_id": delivery_id,
                    "provider_id": provider_message_id,
                },
                commit=True,
            )

            return delivery_id

        except TransientNotificationError as e:
            # Transient error: network issue, rate limit, etc.
            logger.warning("%s Transient error sending notification: %s", correlation, e)
            _record_delivery_failure(
                db,
                delivery_id,
                alert_id,
                run_id,
                channel,
                f"Transient error: {str(e)}",
            )

            # Retry if notifier supports it
            if notifier.supports_retry():
                logger.info(
                    "%s Retrying notification (attempt %s/3)",
                    correlation,
                    celery_task.request.retries + 1,
                )
                celery_task.retry(exc=e)
            return None

        except PermanentNotificationError as e:
            # Permanent error: invalid recipient, blocked, etc.
            logger.error("%s Permanent error sending notification: %s", correlation, e)
            _record_delivery_failure(
                db,
                delivery_id,
                alert_id,
                run_id,
                channel,
                f"Permanent error: {str(e)}",
            )
            # Don't retry
            return None

        except Exception as e:
            # Unknown error: treat as transient (conservative)
            logger.error("%s Unknown error sending notification: %s", correlation, e)
            _record_delivery_failure(
                db, delivery_id, alert_id, run_id, channel, f"Unknown error: {str(e)}"
            )

            # Retry
            celery_task.retry(exc=e)
            return None

    except Exception as e:
        logger.error("%s Fatal error in send_notification: %s", correlation, e)
        db.rollback()
        raise

    finally:
        db.close()


def _get_recipient(alert: Alert, channel: str):
    """
    Get recipient identifier for channel.

    For testing: Uses environment variables.
    In production: Will get from user profile after auth is implemented.

    Args:
        alert: Alert model instance
        channel: Channel name

    Returns:
        Recipient identifier (email, phone, chat_id, etc.)
    """
    import os

    if channel == "email":
        # For testing: Use env variable
        # TODO: Get from user.email after auth is implemented
        return os.getenv("ALERT_RECIPIENT_EMAIL", "tanyamasvitaog@gmail.com")

    elif channel == "telegram":
        # Prefer linked chat_id if available, fallback to env for testing
        try:
            from app.database import SessionLocal
            from app.services.telegram.links import get_active_link_by_user_id

            db = SessionLocal()
            link = get_active_link_by_user_id(db, alert.user_id)
            db.close()
            if link:
                return link.chat_id
        except Exception:
            pass

        return os.getenv("ALERT_TELEGRAM_CHAT_ID")

    elif channel == "whatsapp":
        # TODO: Get from user profile after auth
        return os.getenv("ALERT_WHATSAPP_NUMBER")

    elif channel == "slack":
        # Prefer linked Slack config if available, fallback to webhook env
        try:
            from app.database import SessionLocal
            from app.services.slack.links import get_active_link_by_user_id

            db = SessionLocal()
            link = get_active_link_by_user_id(db, alert.user_id)
            db.close()
            if link:
                return link
        except Exception:
            pass

        return os.getenv("ALERT_SLACK_WEBHOOK_URL") or os.getenv("SLACK_DEFAULT_CHANNEL_ID")

    elif channel == "discord":
        # Prefer linked Discord channel if available, fallback to env
        try:
            from app.database import SessionLocal
            from app.services.discord.links import get_active_link_by_user_id

            db = SessionLocal()
            link = get_active_link_by_user_id(db, alert.user_id)
            db.close()
            if link:
                return link.channel_id
        except Exception:
            pass

        return os.getenv("ALERT_DISCORD_CHANNEL_ID")

    else:
        return None


def _record_delivery_failure(
    db,
    delivery_id: str,
    alert_id: str,
    run_id: str,
    channel: str,
    error_message: str,
):
    """
    Record failed delivery in database.

    Used for:
    - Debugging delivery issues
    - Monitoring delivery rates
    - User notifications about failures
    """
    try:
        delivery = NotificationDelivery(
            id=uuid.UUID(delivery_id),
            alert_run_id=uuid.UUID(run_id),
            channel=channel,
            status="failed",
            error_message=error_message[:1000],  # Truncate long errors
            sent_at=datetime.utcnow(),
        )
        db.add(delivery)
        db.commit()

        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if alert:
            record_event_safe(
                db,
                user_id=alert.user_id,
                event_name="notification.failed",
                source="system",
                platform=channel,
                entity_type="alert_run",
                entity_id=str(run_id),
                metadata={
                    "alert_id": str(alert_id),
                    "channel": channel,
                    "delivery_id": delivery_id,
                    "error_message": error_message[:300],
                },
                commit=True,
            )
            try:
                create_notification(
                    db,
                    user_id=alert.user_id,
                    notification_type="delivery_failed",
                    title=f"Notification delivery failed ({channel})",
                    message=error_message[:400],
                    metadata={
                        "alert_id": str(alert_id),
                        "run_id": str(run_id),
                        "channel": channel,
                        "error_message": error_message[:1000],
                    },
                    action_url=f"/app/alerts/{alert_id}/runs/{run_id}",
                    action_label="View run",
                    dedupe_key=f"delivery_failed:{run_id}:{channel}",
                    dedupe_window_seconds=3600,
                )
            except Exception as inbox_error:
                logger.warning(
                    "Failed to create in-app delivery failure notification "
                    "for alert_id=%s run_id=%s channel=%s: %s",
                    alert_id,
                    run_id,
                    channel,
                    inbox_error,
                )
    except Exception as e:
        logger.error(f"Failed to record delivery failure: {e}")
        db.rollback()
