"""
Celery application configuration.

Celery is used for:
1. Scheduled tasks (Celery Beat) - Check alerts every minute
2. Background workers - Execute alerts, send notifications

Architecture:
- Redis as broker (task queue)
- Redis as result backend (task results)
- Multiple workers for parallel execution
- Beat scheduler for periodic tasks

Configuration decisions:
- task_acks_late: Acknowledge after completion (prevents task loss)
- worker_prefetch_multiplier: How many tasks to prefetch (1 = fair distribution)
- task_reject_on_worker_lost: Re-queue if worker dies
- result_expires: Clean up old results after 1 hour
"""

from celery import Celery
from celery.signals import worker_ready
from pathlib import Path
from dotenv import load_dotenv
import os
from app.lib.env_guard import validate_runtime_env

# Load .env from backend-worker root regardless of cwd
load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")

# Redis connection URLs
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", REDIS_URL)
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", REDIS_URL)

# Create Celery application
app = Celery(
    "mintmine_alerts",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=[
        "app.services.alerts.scheduler",
        "app.services.alerts.executor",
        "app.services.alerts.notifier",
        "app.services.billing.tasks",
    ],
)

# Celery configuration
app.conf.update(
    # Task execution
    task_acks_late=True,  # Acknowledge after task completes (not before)
    task_reject_on_worker_lost=True,  # Re-queue if worker crashes
    worker_prefetch_multiplier=1,  # Fair task distribution (take 1 task at a time)

    # Result backend
    result_expires=3600,  # Results expire after 1 hour
    result_persistent=True,  # Persist results to disk (with Redis AOF)

    # Serialization
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],

    # Timezone
    timezone="UTC",
    enable_utc=True,

    # Retry policy
    task_default_retry_delay=60,  # Retry after 60 seconds
    task_max_retries=3,  # Max 3 retries before giving up

    # Monitoring
    worker_send_task_events=True,  # Send events for monitoring
    task_send_sent_event=True,  # Track when task is sent to worker
)

# Celery Beat schedule (periodic tasks)
app.conf.beat_schedule = {
    "check-alerts-due": {
        "task": "app.services.alerts.scheduler.check_alerts_due",
        "schedule": 60.0,  # Every 60 seconds
        "options": {
            "expires": 55,  # Expire if not picked up in 55 seconds
        },
    },
    "audit-billing-usage-counters": {
        "task": "app.services.billing.tasks.audit_usage_counters",
        "schedule": 86400.0,  # Daily
        "options": {
            "expires": 3600,
        },
    },
}


@app.task(bind=True)
def debug_task(self):
    """
    Debug task to test Celery setup.

    Usage:
        from app.celery_app import debug_task
        debug_task.delay()
    """
    print(f"Request: {self.request!r}")
    return "Celery is working!"


if __name__ == "__main__":
    app.start()


@worker_ready.connect
def _validate_worker_env(*_args, **_kwargs):
    """Fail fast on startup if required integration env vars are missing."""
    validate_runtime_env(process_name="celery-worker")
