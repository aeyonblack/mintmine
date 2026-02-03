"""
Smart Alerts Service

This package contains the core alert system components:
- Scheduler: Determines which alerts to run
- Executor: Executes searches and prepares results
- Deduplicator: Filters out seen results
- Notifiers: Send notifications via various channels
"""

from app.services.alerts.scheduler import check_alerts_due, update_alert_schedule
from app.services.alerts.executor import execute_alert
from app.services.alerts.deduplicator import ResultDeduplicator
from app.services.alerts.notifier import send_notification

__all__ = [
    "check_alerts_due",
    "update_alert_schedule",
    "execute_alert",
    "ResultDeduplicator",
    "send_notification",
]
