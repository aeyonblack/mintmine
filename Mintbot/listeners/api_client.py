"""
API client for Mintmine backend REST API.

Synchronous httpx client (Bolt handlers are sync).
"""

import os
import logging
import httpx

logger = logging.getLogger(__name__)

BASE_URL = os.getenv("MINTMINE_API_URL", "http://localhost:8000")
TIMEOUT = 10
RUN_ONCE_TIMEOUT = int(os.getenv("MINTMINE_RUN_ONCE_TIMEOUT_SECONDS", "600"))


def _url(path: str) -> str:
    return f"{BASE_URL}{path}"


def get_alerts():
    """GET /api/alerts — returns list of alert dicts."""
    try:
        resp = httpx.get(_url("/api/alerts"), timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error(f"Failed to fetch alerts: {e}")
        return None


def get_alert(alert_id: str):
    """GET /api/alerts/{id} — returns single alert dict."""
    try:
        resp = httpx.get(_url(f"/api/alerts/{alert_id}"), timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error(f"Failed to fetch alert {alert_id}: {e}")
        return None


def update_alert(alert_id: str, data: dict):
    """PUT /api/alerts/{id} — returns updated alert dict."""
    try:
        resp = httpx.put(_url(f"/api/alerts/{alert_id}"), json=data, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error(f"Failed to update alert {alert_id}: {e}")
        return None


def run_alert(alert_id: str):
    """POST /api/alerts/{id}/test — trigger immediate execution."""
    try:
        resp = httpx.post(_url(f"/api/alerts/{alert_id}/test"), timeout=30)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error(f"Failed to run alert {alert_id}: {e}")
        return None


def run_once_alert(data: dict):
    """POST /api/alerts/run-once — create and execute a once-off alert."""
    try:
        resp = httpx.post(_url("/api/alerts/run-once"), json=data, timeout=RUN_ONCE_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error(f"Failed to run once-off alert: {e}")
        return None


def find_alert_by_name(query: str):
    """Search alerts by case-insensitive name substring. Returns first match or None."""
    alerts = get_alerts()
    if not alerts:
        return None
    query_lower = query.strip().lower()
    for alert in alerts:
        if query_lower in alert.get("name", "").lower():
            return alert
    return None
