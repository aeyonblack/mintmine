"""
Engagement event helpers.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any
import logging
import uuid

from sqlalchemy.orm import Session

from app.models.engagement import EngagementEvent


logger = logging.getLogger(__name__)

ENGAGEMENT_RANGE_DAYS = {
    "7d": 7,
    "14d": 14,
    "30d": 30,
    "60d": 60,
}

RETENTION_DAYS = 90
_PRUNE_INTERVAL = timedelta(hours=6)
_last_prune_at: datetime | None = None


def parse_range_days(range_value: str) -> int:
    return ENGAGEMENT_RANGE_DAYS.get((range_value or "").lower().strip(), 7)


def get_range_start(range_value: str) -> datetime:
    return datetime.utcnow() - timedelta(days=parse_range_days(range_value))


def record_event_safe(
    db: Session,
    *,
    user_id: uuid.UUID,
    event_name: str,
    source: str = "system",
    platform: str = "backend",
    entity_type: str | None = None,
    entity_id: str | None = None,
    metadata: dict[str, Any] | None = None,
    commit: bool = False,
) -> EngagementEvent | None:
    """
    Best-effort event recorder.

    Never raises to caller. Use commit=False inside broader business transactions.
    """
    try:
        event = EngagementEvent(
            user_id=user_id,
            event_name=(event_name or "").strip()[:80],
            source=(source or "system").strip()[:40],
            platform=(platform or "backend").strip()[:30],
            entity_type=(entity_type or None),
            entity_id=(entity_id or None),
            metadata_json=metadata or {},
        )
        db.add(event)
        if commit:
            db.commit()
        return event
    except Exception as exc:
        if commit:
            db.rollback()
        logger.warning("engagement_event_record_failed event=%s error=%s", event_name, exc)
        return None


def prune_events_if_due(db: Session) -> int:
    """
    Prune old engagement events based on 90-day retention.
    Throttled to run at most once per process every 6 hours.
    """
    global _last_prune_at

    now = datetime.utcnow()
    if _last_prune_at and (now - _last_prune_at) < _PRUNE_INTERVAL:
        return 0

    cutoff = now - timedelta(days=RETENTION_DAYS)
    deleted = (
        db.query(EngagementEvent)
        .filter(EngagementEvent.created_at < cutoff)
        .delete(synchronize_session=False)
    )
    db.commit()
    _last_prune_at = now
    return deleted
