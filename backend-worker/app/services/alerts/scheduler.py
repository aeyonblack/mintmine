"""
Alert Scheduler

Responsible for determining which alerts should run and enqueueing them.

Design:
- Single periodic task runs every 60 seconds (check_alerts_due)
- Queries database for alerts where next_run_at <= NOW()
- Uses SELECT FOR UPDATE SKIP LOCKED to prevent race conditions
- Immediately updates next_run_at to prevent double-execution
- Enqueues execute_alert task for each alert

Why this approach?
- Database is source of truth for schedules
- Easy to update schedules dynamically (no restart needed)
- SKIP LOCKED prevents multiple workers from processing same alert
- Idempotent: Safe to run multiple times

Scalability:
- Current: 1,000 alerts checked per minute = no problem
- Scale: 100,000 alerts → batch in chunks of 1000
"""

from app.celery_app import app
from app.database import SessionLocal
from app.models.alert import Alert
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@app.task(name="app.services.alerts.scheduler.check_alerts_due")
def check_alerts_due():
    """
    Find all alerts that should run now and enqueue them.

    This task runs every 60 seconds via Celery Beat.

    Algorithm:
    1. Query alerts where next_run_at <= NOW() AND enabled = true
    2. Use FOR UPDATE SKIP LOCKED to prevent race conditions
    3. For each alert:
       a. Enqueue execute_alert task
       b. Immediately update next_run_at to prevent double-execution
    4. Commit transaction

    Returns:
        Number of alerts enqueued

    Notes:
    - This is idempotent: safe to run multiple times
    - SKIP LOCKED prevents multiple Celery Beat instances from
      processing the same alert
    """
    from app.services.alerts.executor import execute_alert

    db = SessionLocal()
    try:
        # Query alerts due now (with row-level lock)
        alerts_due = (
            db.query(Alert)
            .filter(
                Alert.enabled == True,
                Alert.is_once_off == False,
                Alert.next_run_at <= datetime.utcnow(),
            )
            .with_for_update(skip_locked=True)
            .limit(1000)  # Process max 1000 alerts per run
            .all()
        )

        if not alerts_due:
            logger.info("No alerts due")
            return 0

        logger.info(f"Found {len(alerts_due)} alerts due for execution")

        # Enqueue execution tasks
        for alert in alerts_due:
            try:
                # Enqueue execution task
                execute_alert.delay(str(alert.id))

                # Immediately update next_run_at to prevent double-execution
                alert.next_run_at = alert.calculate_next_run()

                logger.info(
                    f"Enqueued alert {alert.id} ({alert.name}), "
                    f"next run: {alert.next_run_at}"
                )

            except Exception as e:
                logger.error(f"Failed to enqueue alert {alert.id}: {e}")
                # Continue processing other alerts

        # Commit all next_run_at updates
        db.commit()

        return len(alerts_due)

    except Exception as e:
        logger.error(f"Error in check_alerts_due: {e}")
        db.rollback()
        raise

    finally:
        db.close()


@app.task(name="app.services.alerts.scheduler.update_alert_schedule")
def update_alert_schedule(alert_id: str):
    """
    Update the schedule for a specific alert.

    Called when:
    - Alert frequency is changed
    - Alert is paused/resumed
    - Alert timezone is updated

    Args:
        alert_id: UUID of alert to update

    This recalculates next_run_at based on current settings.
    """
    db = SessionLocal()
    try:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            logger.warning(f"Alert {alert_id} not found")
            return

        if not alert.enabled:
            logger.info(f"Alert {alert_id} is disabled, skipping schedule update")
            return

        # Recalculate next run
        old_next_run = alert.next_run_at
        alert.next_run_at = alert.calculate_next_run()
        db.commit()

        logger.info(
            f"Updated schedule for alert {alert_id}: "
            f"{old_next_run} → {alert.next_run_at}"
        )

    except Exception as e:
        logger.error(f"Error updating schedule for alert {alert_id}: {e}")
        db.rollback()
        raise

    finally:
        db.close()
