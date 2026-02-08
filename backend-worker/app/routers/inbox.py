"""
Inbox Router

User-facing in-app notifications.
"""

from __future__ import annotations

from typing import Any, Optional, Literal
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, field_serializer
from sqlalchemy.orm import Session

from app.database import get_db
from app.lib.user_context import resolve_user_context
from app.services.inbox.service import (
    list_notifications,
    count_notifications,
    get_unread_count,
    mark_notification_read,
    mark_all_notifications_read,
    delete_notification,
    delete_all_notifications,
)

router = APIRouter(prefix="/api/inbox", tags=["inbox"])


class InAppNotificationResponse(BaseModel):
    id: Any
    user_id: Any
    type: str
    title: str
    message: str
    status: str
    read_at: Optional[Any] = None
    action_url: Optional[str] = None
    action_label: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
    dedupe_key: Optional[str] = None
    created_at: Any
    updated_at: Any

    @field_serializer("id", "user_id")
    def serialize_uuid(self, value: Any) -> str:
        return str(value)

    class Config:
        from_attributes = True


class UnreadCountResponse(BaseModel):
    unread_count: int


class CountResponse(BaseModel):
    count: int


class MarkReadResponse(BaseModel):
    ok: bool
    notification: Optional[InAppNotificationResponse] = None


class MarkAllReadResponse(BaseModel):
    ok: bool
    updated_count: int


class DeleteResponse(BaseModel):
    ok: bool


class DeleteAllResponse(BaseModel):
    ok: bool
    deleted_count: int


def _serialize_notification(notification) -> InAppNotificationResponse:
    return InAppNotificationResponse(
        id=notification.id,
        user_id=notification.user_id,
        type=notification.type,
        title=notification.title,
        message=notification.message,
        status=notification.status,
        read_at=notification.read_at,
        action_url=notification.action_url,
        action_label=notification.action_label,
        metadata=notification.metadata_json or {},
        dedupe_key=notification.dedupe_key,
        created_at=notification.created_at,
        updated_at=notification.updated_at,
    )


@router.get("", response_model=list[InAppNotificationResponse])
async def get_inbox_notifications(
    request: Request,
    status: Literal["all", "unread", "read"] = "all",
    type: str | None = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    notifications = list_notifications(
        db,
        user_id=user_ctx.user_id,
        status=status,
        notification_type=type,
        limit=limit,
        offset=offset,
    )
    return [_serialize_notification(notification) for notification in notifications]


@router.get("/unread-count", response_model=UnreadCountResponse)
async def get_inbox_unread_count(
    request: Request,
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    return {"unread_count": get_unread_count(db, user_id=user_ctx.user_id)}


@router.get("/count", response_model=CountResponse)
async def get_inbox_count(
    request: Request,
    status: Literal["all", "unread", "read"] = "all",
    type: str | None = None,
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    return {
        "count": count_notifications(
            db,
            user_id=user_ctx.user_id,
            status=status,
            notification_type=type,
        )
    }


@router.post("/{notification_id}/read", response_model=MarkReadResponse)
async def mark_inbox_notification_read(
    notification_id: str,
    request: Request,
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    try:
        notification_uuid = uuid.UUID(notification_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid notification id") from exc

    notification = mark_notification_read(
        db,
        user_id=user_ctx.user_id,
        notification_id=notification_uuid,
    )
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    return {"ok": True, "notification": _serialize_notification(notification)}


@router.delete("/{notification_id}", response_model=DeleteResponse)
async def delete_inbox_notification(
    notification_id: str,
    request: Request,
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    try:
        notification_uuid = uuid.UUID(notification_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid notification id") from exc

    deleted = delete_notification(
        db,
        user_id=user_ctx.user_id,
        notification_id=notification_uuid,
    )
    if not deleted:
        raise HTTPException(status_code=404, detail="Notification not found")

    return {"ok": True}


@router.post("/read-all", response_model=MarkAllReadResponse)
async def mark_all_inbox_notifications_read(
    request: Request,
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    updated_count = mark_all_notifications_read(db, user_id=user_ctx.user_id)
    return {"ok": True, "updated_count": updated_count}


@router.delete("", response_model=DeleteAllResponse)
async def delete_all_inbox_notifications(
    request: Request,
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    deleted_count = delete_all_notifications(db, user_id=user_ctx.user_id)
    return {"ok": True, "deleted_count": deleted_count}
