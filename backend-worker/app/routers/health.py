"""
Health Check Router

Monitoring endpoints for alert system health.

Endpoints:
- GET /api/health              Overall system health
- GET /api/health/alerts       Alert system health
- GET /api/health/celery       Celery worker health
- GET /api/health/channels     Notification channel health

Used by:
- Monitoring systems (Datadog, New Relic, etc.)
- Load balancers (health checks)
- Admin dashboard (system status)
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import get_db
from app.models.alert import Alert, AlertRun
from app.services.alerts.notifiers.factory import NotifierFactory
from datetime import datetime, timedelta
from typing import Dict
import logging

router = APIRouter(prefix="/api/health", tags=["health"])
logger = logging.getLogger(__name__)


@router.get("")
async def health_check(db: Session = Depends(get_db)):
    """
    Overall system health check.

    Returns:
        {
          "status": "healthy" | "degraded" | "unhealthy",
          "timestamp": "2024-01-15T10:30:00Z",
          "services": {
            "database": "healthy",
            "celery": "healthy",
            "redis": "healthy"
          }
        }
    """
    checks = {}

    # Database check
    try:
        db.execute(text("SELECT 1"))
        checks["database"] = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        checks["database"] = "unhealthy"

    # Redis check (via Celery)
    try:
        from app.celery_app import app as celery_app

        celery_app.backend.get("health_check_key")
        checks["redis"] = "healthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        checks["redis"] = "unhealthy"

    # Celery worker check
    try:
        from app.celery_app import app as celery_app

        # Use timeout to avoid hanging
        inspect = celery_app.control.inspect(timeout=2.0)
        # Check for registered workers (not just active tasks)
        stats = inspect.stats()
        logger.info(f"Celery stats result: {stats}, type: {type(stats)}, bool: {bool(stats)}")

        if stats and len(stats) > 0:
            checks["celery"] = "healthy"
        else:
            logger.warning(f"No Celery workers found. Stats: {stats}")
            checks["celery"] = "degraded"
    except Exception as e:
        logger.error(f"Celery health check failed: {e}")
        checks["celery"] = "unhealthy"

    # Overall status
    if all(status == "healthy" for status in checks.values()):
        overall_status = "healthy"
    elif any(status == "unhealthy" for status in checks.values()):
        overall_status = "unhealthy"
    else:
        overall_status = "degraded"

    return {
        "status": overall_status,
        "timestamp": datetime.utcnow().isoformat(),
        "services": checks,
    }


@router.get("/alerts")
async def alerts_health(db: Session = Depends(get_db)):
    """
    Alert system health metrics.

    Returns:
        {
          "status": "healthy",
          "metrics": {
            "total_alerts": 42,
            "enabled_alerts": 38,
            "alerts_due_now": 3,
            "recent_failures": 2,
            "avg_execution_time_ms": 1250
          }
        }
    """
    try:
        # Count alerts
        total_alerts = db.query(Alert).count()
        enabled_alerts = db.query(Alert).filter(Alert.enabled == True).count()
        alerts_due = (
            db.query(Alert)
            .filter(Alert.enabled == True, Alert.next_run_at <= datetime.utcnow())
            .count()
        )

        # Recent failures (last 24h)
        yesterday = datetime.utcnow() - timedelta(hours=24)
        recent_failures = (
            db.query(AlertRun)
            .filter(AlertRun.status == "error", AlertRun.started_at >= yesterday)
            .count()
        )

        # Average execution time (last 100 runs)
        recent_runs = (
            db.query(AlertRun)
            .filter(AlertRun.status == "success")
            .order_by(AlertRun.started_at.desc())
            .limit(100)
            .all()
        )

        if recent_runs:
            avg_exec_time = sum(r.execution_time_ms for r in recent_runs) / len(
                recent_runs
            )
        else:
            avg_exec_time = 0

        # Determine health status
        if recent_failures > 10:
            status = "degraded"
        else:
            status = "healthy"

        return {
            "status": status,
            "metrics": {
                "total_alerts": total_alerts,
                "enabled_alerts": enabled_alerts,
                "alerts_due_now": alerts_due,
                "recent_failures": recent_failures,
                "avg_execution_time_ms": int(avg_exec_time),
            },
        }

    except Exception as e:
        logger.error(f"Alert health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
        }


@router.get("/celery")
async def celery_health():
    """
    Celery worker and queue health.

    Returns:
        {
          "status": "healthy",
          "workers": {
            "worker1@hostname": {
              "status": "online",
              "active_tasks": 3,
              "processed_tasks": 1234
            }
          },
          "queues": {
            "default": {
              "pending_tasks": 12
            }
          }
        }
    """
    try:
        from app.celery_app import app as celery_app

        inspect = celery_app.control.inspect()

        # Worker stats
        workers = {}
        active = inspect.active() or {}
        stats = inspect.stats() or {}

        for worker_name in active.keys():
            worker_stats = stats.get(worker_name, {})
            workers[worker_name] = {
                "status": "online",
                "active_tasks": len(active.get(worker_name, [])),
                "processed_tasks": worker_stats.get("total", {}).get(
                    "worker.tasks.processed", 0
                ),
            }

        # Queue stats (approximate)
        # Note: Getting exact queue length requires Redis query
        try:
            from redis import Redis
            import os

            redis_url = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
            redis_client = Redis.from_url(redis_url)

            queues = {
                "default": {
                    "pending_tasks": redis_client.llen("celery"),
                }
            }
        except Exception:
            queues = {"default": {"pending_tasks": "unknown"}}

        # Overall status
        if len(workers) > 0:
            status = "healthy"
        else:
            status = "degraded"

        return {
            "status": status,
            "workers": workers,
            "queues": queues,
        }

    except Exception as e:
        logger.error(f"Celery health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
        }


@router.get("/channels")
async def channels_health():
    """
    Notification channel health.

    Returns:
        {
          "status": "healthy",
          "channels": {
            "email": {
              "status": "healthy",
              "provider": "Resend",
              "initialized": true
            },
            "telegram": {
              "status": "not_configured",
              "initialized": false
            }
          }
        }
    """
    channels = {}

    # Check each supported channel
    for channel in NotifierFactory.get_supported_channels():
        try:
            notifier = NotifierFactory.get_notifier(channel)
            if notifier:
                channels[channel] = {
                    "status": "healthy",
                    "provider": notifier.__class__.__name__.replace("Notifier", ""),
                    "initialized": True,
                }
            else:
                channels[channel] = {
                    "status": "not_configured",
                    "initialized": False,
                }
        except Exception as e:
            channels[channel] = {
                "status": "unhealthy",
                "error": str(e),
                "initialized": False,
            }

    # Overall status
    healthy_count = sum(
        1 for c in channels.values() if c.get("status") == "healthy"
    )
    if healthy_count > 0:
        overall_status = "healthy"
    else:
        overall_status = "degraded"

    return {
        "status": overall_status,
        "channels": channels,
    }
