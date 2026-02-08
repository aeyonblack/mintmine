"""
Inbox service

CRUD helpers for in-app notifications with optional short-window dedupe.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any
import uuid

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.inbox import InAppNotification


def _now_utc() -> datetime:
    return datetime.utcnow()


def create_notification(
    db: Session,
    *,
    user_id: uuid.UUID,
    notification_type: str,
    title: str,
    message: str,
    metadata: dict[str, Any] | None = None,
    action_url: str | None = None,
    action_label: str | None = None,
    dedupe_key: str | None = None,
    dedupe_window_seconds: int = 0,
) -> InAppNotification:
    """
    Create a notification for a user.

    If dedupe_key + dedupe_window_seconds are provided, an existing recent unread
    notification with the same user/type/dedupe_key is reused.
    """
    created_at_floor = None
    if dedupe_key and dedupe_window_seconds > 0:
        created_at_floor = _now_utc() - timedelta(seconds=dedupe_window_seconds)
        existing = (
            db.query(InAppNotification)
            .filter(InAppNotification.user_id == user_id)
            .filter(InAppNotification.type == notification_type)
            .filter(InAppNotification.status == "unread")
            .filter(InAppNotification.dedupe_key == dedupe_key)
            .filter(InAppNotification.created_at >= created_at_floor)
            .order_by(InAppNotification.created_at.desc())
            .first()
        )
        if existing:
            return existing

    notification = InAppNotification(
        user_id=user_id,
        type=notification_type,
        title=title[:255],
        message=message,
        metadata_json=metadata or {},
        action_url=action_url,
        action_label=action_label[:80] if action_label else None,
        dedupe_key=dedupe_key[:255] if dedupe_key else None,
        status="unread",
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def create_notification_with_new_session(
    *,
    user_id: uuid.UUID,
    notification_type: str,
    title: str,
    message: str,
    metadata: dict[str, Any] | None = None,
    action_url: str | None = None,
    action_label: str | None = None,
    dedupe_key: str | None = None,
    dedupe_window_seconds: int = 0,
) -> InAppNotification | None:
    """
    Session-owning wrapper for call-sites without an existing DB session.
    """
    db = SessionLocal()
    try:
        return create_notification(
            db=db,
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            message=message,
            metadata=metadata,
            action_url=action_url,
            action_label=action_label,
            dedupe_key=dedupe_key,
            dedupe_window_seconds=dedupe_window_seconds,
        )
    except Exception:
        db.rollback()
        return None
    finally:
        db.close()


def list_notifications(
    db: Session,
    *,
    user_id: uuid.UUID,
    status: str = "all",
    notification_type: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[InAppNotification]:
    query = db.query(InAppNotification).filter(InAppNotification.user_id == user_id)

    if status == "unread":
        query = query.filter(InAppNotification.status == "unread")
    elif status == "read":
        query = query.filter(InAppNotification.status == "read")

    if notification_type:
        query = query.filter(InAppNotification.type == notification_type)

    return (
        query.order_by(InAppNotification.created_at.desc())
        .offset(max(offset, 0))
        .limit(max(1, min(limit, 200)))
        .all()
    )


def count_notifications(
    db: Session,
    *,
    user_id: uuid.UUID,
    status: str = "all",
    notification_type: str | None = None,
) -> int:
    query = db.query(InAppNotification).filter(InAppNotification.user_id == user_id)

    if status == "unread":
        query = query.filter(InAppNotification.status == "unread")
    elif status == "read":
        query = query.filter(InAppNotification.status == "read")

    if notification_type:
        query = query.filter(InAppNotification.type == notification_type)

    return query.count()


def get_unread_count(db: Session, *, user_id: uuid.UUID) -> int:
    return (
        db.query(InAppNotification)
        .filter(InAppNotification.user_id == user_id, InAppNotification.status == "unread")
        .count()
    )


def mark_notification_read(
    db: Session,
    *,
    user_id: uuid.UUID,
    notification_id: uuid.UUID,
) -> InAppNotification | None:
    notification = (
        db.query(InAppNotification)
        .filter(InAppNotification.id == notification_id, InAppNotification.user_id == user_id)
        .first()
    )
    if not notification:
        return None

    if notification.status != "read":
        notification.status = "read"
        notification.read_at = _now_utc()
        db.commit()
        db.refresh(notification)
    return notification


def mark_all_notifications_read(db: Session, *, user_id: uuid.UUID) -> int:
    notifications = (
        db.query(InAppNotification)
        .filter(InAppNotification.user_id == user_id, InAppNotification.status == "unread")
        .all()
    )

    if not notifications:
        return 0

    now = _now_utc()
    for notification in notifications:
        notification.status = "read"
        notification.read_at = now

    db.commit()
    return len(notifications)


def delete_notification(
    db: Session,
    *,
    user_id: uuid.UUID,
    notification_id: uuid.UUID,
) -> bool:
    notification = (
        db.query(InAppNotification)
        .filter(InAppNotification.id == notification_id, InAppNotification.user_id == user_id)
        .first()
    )
    if not notification:
        return False

    db.delete(notification)
    db.commit()
    return True


def delete_all_notifications(db: Session, *, user_id: uuid.UUID) -> int:
    query = db.query(InAppNotification).filter(InAppNotification.user_id == user_id)
    deleted_count = query.count()
    if deleted_count == 0:
        return 0

    query.delete(synchronize_session=False)
    db.commit()
    return deleted_count
