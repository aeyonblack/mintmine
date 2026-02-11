"""
Engagement Router

User-facing engagement analytics and event tracking.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Literal, Mapping
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, field_serializer
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.lib.user_context import resolve_user_context
from app.models.alert import Alert, AlertRun, NotificationDelivery
from app.models.engagement import EngagementEvent
from app.services.engagement.events import (
    parse_range_days,
    get_range_start,
    prune_events_if_due,
    record_event_safe,
)


router = APIRouter(prefix="/api/engagement", tags=["engagement"])

VALID_RANGES = {"7d", "14d", "30d", "60d"}
KNOWN_RESULT_SOURCES = {"reddit", "hackernews", "producthunt", "googleplay", "appstore"}


class EngagementEventCreateRequest(BaseModel):
    event_name: str = Field(..., min_length=1, max_length=80)
    source: str = Field(default="web", max_length=40)
    platform: str = Field(default="web", max_length=30)
    entity_type: str | None = Field(default=None, max_length=40)
    entity_id: str | None = Field(default=None, max_length=120)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EngagementEventResponse(BaseModel):
    id: Any
    event_name: str
    source: str
    platform: str
    entity_type: str | None = None
    entity_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

    @field_serializer("id")
    def _serialize_id(self, value: Any) -> str:
        return str(value)


class OverviewResponse(BaseModel):
    range: str
    days: int
    alerts_total: int
    active_alerts: int
    runs_total: int
    runs_completed: int
    runs_failed: int
    run_success_rate: float
    notifications_sent: int
    notifications_failed: int
    delivery_success_rate: float
    unique_results_viewed: int
    top_channel: str | None = None


class TimeSeriesPoint(BaseModel):
    date: str
    runs_total: int
    runs_completed: int
    runs_failed: int
    notifications_sent: int
    notifications_failed: int
    ui_events: int


class TimeSeriesResponse(BaseModel):
    range: str
    days: int
    points: list[TimeSeriesPoint]


class ChannelBreakdownItem(BaseModel):
    channel: str
    notifications_sent: int
    notifications_failed: int
    delivery_success_rate: float
    runs_triggered: int


class ChannelsResponse(BaseModel):
    range: str
    days: int
    channels: list[ChannelBreakdownItem]


class ActivityResponse(BaseModel):
    range: str
    days: int
    items: list[EngagementEventResponse]
    event_counts: dict[str, int]


def _validate_range(range_value: str) -> str:
    normalized = (range_value or "").lower().strip()
    if normalized not in VALID_RANGES:
        raise HTTPException(status_code=400, detail="range must be one of: 7d, 14d, 30d, 60d")
    return normalized


def _ratio(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    return round((numerator / denominator) * 100, 2)


def _sent_delivery_case():
    return case(
        (
            NotificationDelivery.status.in_(["sent", "delivered", "opened", "clicked"]),
            1,
        ),
        else_=0,
    )


def _failed_delivery_case():
    return case((NotificationDelivery.status == "failed", 1), else_=0)


def _build_day_range(start: datetime, end: datetime) -> list[str]:
    cursor = start.date()
    end_date = end.date()
    days: list[str] = []
    while cursor <= end_date:
        days.append(cursor.isoformat())
        cursor += timedelta(days=1)
    return days


def _coerce_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _normalize_result_source(value: Any) -> str:
    source = _coerce_text(value).lower()
    if source in KNOWN_RESULT_SOURCES:
        return source
    return ""


def _normalize_result_url(value: Any) -> str:
    raw_url = _coerce_text(value)
    if not raw_url:
        return ""

    try:
        parsed = urlparse(raw_url)
    except Exception:
        return ""

    host = parsed.netloc.lower().strip()
    if host.startswith("www."):
        host = host[4:]
    path = (parsed.path or "").strip().rstrip("/")

    if not host:
        return ""
    if path:
        return f"{host}{path.lower()}"
    return host


def _canonical_result_key(entity_id: Any, metadata: Any) -> str | None:
    metadata_map: Mapping[str, Any] = metadata if isinstance(metadata, Mapping) else {}

    raw_key = _coerce_text(metadata_map.get("result_key"))
    if raw_key:
        return raw_key.lower()

    source = _normalize_result_source(
        metadata_map.get("result_source") or metadata_map.get("source")
    )
    raw_id = _coerce_text(metadata_map.get("result_id")) or _coerce_text(entity_id)
    if raw_id:
        normalized_id = raw_id.lower()
        if ":" in normalized_id:
            prefix, _, suffix = normalized_id.partition(":")
            if prefix in KNOWN_RESULT_SOURCES and suffix:
                return f"{prefix}:{suffix}"
            return normalized_id
        if source:
            return f"{source}:{normalized_id}"
        return f"id:{normalized_id}"

    normalized_url = _normalize_result_url(metadata_map.get("result_url") or metadata_map.get("url"))
    if normalized_url:
        if source:
            return f"{source}:url:{normalized_url}"
        return f"url:{normalized_url}"

    return None


@router.post("/events")
async def create_engagement_event(
    payload: EngagementEventCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    prune_events_if_due(db)

    event = record_event_safe(
        db,
        user_id=user_ctx.user_id,
        event_name=payload.event_name,
        source=payload.source,
        platform=payload.platform,
        entity_type=payload.entity_type,
        entity_id=payload.entity_id,
        metadata=payload.metadata,
        commit=True,
    )
    if not event:
        raise HTTPException(status_code=500, detail="Failed to record engagement event")

    return {"ok": True}


@router.get("/overview", response_model=OverviewResponse)
async def get_engagement_overview(
    request: Request,
    range: Literal["7d", "14d", "30d", "60d"] = "7d",
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    prune_events_if_due(db)

    range_value = _validate_range(range)
    start = get_range_start(range_value)
    days = parse_range_days(range_value)

    alerts_total = db.query(Alert).filter(Alert.user_id == user_ctx.user_id).count()
    active_alerts = (
        db.query(Alert)
        .filter(
            Alert.user_id == user_ctx.user_id,
            Alert.enabled == True,  # noqa: E712
            Alert.is_once_off == False,  # noqa: E712
        )
        .count()
    )

    runs_base = (
        db.query(AlertRun)
        .join(Alert, AlertRun.alert_id == Alert.id)
        .filter(Alert.user_id == user_ctx.user_id, AlertRun.started_at >= start)
    )
    runs_total = runs_base.count()
    runs_completed = runs_base.filter(AlertRun.status.in_(["success", "no_results"])).count()
    runs_failed = runs_base.filter(AlertRun.status == "error").count()

    deliveries = (
        db.query(
            func.coalesce(func.sum(_sent_delivery_case()), 0).label("sent"),
            func.coalesce(func.sum(_failed_delivery_case()), 0).label("failed"),
        )
        .select_from(NotificationDelivery)
        .join(AlertRun, NotificationDelivery.alert_run_id == AlertRun.id)
        .join(Alert, AlertRun.alert_id == Alert.id)
        .filter(Alert.user_id == user_ctx.user_id, NotificationDelivery.sent_at >= start)
        .first()
    )
    notifications_sent = int(deliveries.sent if deliveries else 0)
    notifications_failed = int(deliveries.failed if deliveries else 0)

    result_open_rows = (
        db.query(EngagementEvent.entity_id, EngagementEvent.metadata_json)
        .filter(
            EngagementEvent.user_id == user_ctx.user_id,
            EngagementEvent.created_at >= start,
            EngagementEvent.event_name == "ui.open_result",
        )
        .all()
    )
    unique_results_viewed = len(
        {
            key
            for key in (
                _canonical_result_key(row.entity_id, row.metadata_json) for row in result_open_rows
            )
            if key
        }
    )

    top_channel_row = (
        db.query(
            NotificationDelivery.channel,
            func.coalesce(func.sum(_sent_delivery_case()), 0).label("sent"),
        )
        .select_from(NotificationDelivery)
        .join(AlertRun, NotificationDelivery.alert_run_id == AlertRun.id)
        .join(Alert, AlertRun.alert_id == Alert.id)
        .filter(Alert.user_id == user_ctx.user_id, NotificationDelivery.sent_at >= start)
        .group_by(NotificationDelivery.channel)
        .order_by(func.coalesce(func.sum(_sent_delivery_case()), 0).desc())
        .first()
    )

    delivery_total = notifications_sent + notifications_failed
    return {
        "range": range_value,
        "days": days,
        "alerts_total": alerts_total,
        "active_alerts": active_alerts,
        "runs_total": runs_total,
        "runs_completed": runs_completed,
        "runs_failed": runs_failed,
        "run_success_rate": _ratio(runs_completed, runs_total),
        "notifications_sent": notifications_sent,
        "notifications_failed": notifications_failed,
        "delivery_success_rate": _ratio(notifications_sent, delivery_total),
        "unique_results_viewed": unique_results_viewed,
        "top_channel": top_channel_row.channel if top_channel_row else None,
    }


@router.get("/timeseries", response_model=TimeSeriesResponse)
async def get_engagement_timeseries(
    request: Request,
    range: Literal["7d", "14d", "30d", "60d"] = "7d",
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    prune_events_if_due(db)

    range_value = _validate_range(range)
    start = get_range_start(range_value)
    now = datetime.utcnow()
    days = parse_range_days(range_value)

    runs_rows = (
        db.query(
            func.date(AlertRun.started_at).label("day"),
            func.count(AlertRun.id).label("runs_total"),
            func.coalesce(
                func.sum(case((AlertRun.status.in_(["success", "no_results"]), 1), else_=0)),
                0,
            ).label("runs_completed"),
            func.coalesce(func.sum(case((AlertRun.status == "error", 1), else_=0)), 0).label(
                "runs_failed"
            ),
        )
        .join(Alert, AlertRun.alert_id == Alert.id)
        .filter(Alert.user_id == user_ctx.user_id, AlertRun.started_at >= start)
        .group_by(func.date(AlertRun.started_at))
        .all()
    )
    runs_map = {
        str(row.day): {
            "runs_total": int(row.runs_total or 0),
            "runs_completed": int(row.runs_completed or 0),
            "runs_failed": int(row.runs_failed or 0),
        }
        for row in runs_rows
    }

    delivery_rows = (
        db.query(
            func.date(NotificationDelivery.sent_at).label("day"),
            func.coalesce(func.sum(_sent_delivery_case()), 0).label("notifications_sent"),
            func.coalesce(func.sum(_failed_delivery_case()), 0).label("notifications_failed"),
        )
        .select_from(NotificationDelivery)
        .join(AlertRun, NotificationDelivery.alert_run_id == AlertRun.id)
        .join(Alert, AlertRun.alert_id == Alert.id)
        .filter(Alert.user_id == user_ctx.user_id, NotificationDelivery.sent_at >= start)
        .group_by(func.date(NotificationDelivery.sent_at))
        .all()
    )
    delivery_map = {
        str(row.day): {
            "notifications_sent": int(row.notifications_sent or 0),
            "notifications_failed": int(row.notifications_failed or 0),
        }
        for row in delivery_rows
    }

    ui_rows = (
        db.query(
            func.date(EngagementEvent.created_at).label("day"),
            func.count(EngagementEvent.id).label("ui_events"),
        )
        .filter(
            EngagementEvent.user_id == user_ctx.user_id,
            EngagementEvent.created_at >= start,
            EngagementEvent.source == "web",
        )
        .group_by(func.date(EngagementEvent.created_at))
        .all()
    )
    ui_map = {str(row.day): int(row.ui_events or 0) for row in ui_rows}

    points: list[dict[str, Any]] = []
    for day in _build_day_range(start, now):
        run_data = runs_map.get(day, {})
        delivery_data = delivery_map.get(day, {})
        points.append(
            {
                "date": day,
                "runs_total": int(run_data.get("runs_total", 0)),
                "runs_completed": int(run_data.get("runs_completed", 0)),
                "runs_failed": int(run_data.get("runs_failed", 0)),
                "notifications_sent": int(delivery_data.get("notifications_sent", 0)),
                "notifications_failed": int(delivery_data.get("notifications_failed", 0)),
                "ui_events": int(ui_map.get(day, 0)),
            }
        )

    return {
        "range": range_value,
        "days": days,
        "points": points,
    }


@router.get("/channels", response_model=ChannelsResponse)
async def get_engagement_channels(
    request: Request,
    range: Literal["7d", "14d", "30d", "60d"] = "7d",
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    prune_events_if_due(db)

    range_value = _validate_range(range)
    start = get_range_start(range_value)
    days = parse_range_days(range_value)

    delivery_rows = (
        db.query(
            NotificationDelivery.channel,
            func.coalesce(func.sum(_sent_delivery_case()), 0).label("notifications_sent"),
            func.coalesce(func.sum(_failed_delivery_case()), 0).label("notifications_failed"),
        )
        .select_from(NotificationDelivery)
        .join(AlertRun, NotificationDelivery.alert_run_id == AlertRun.id)
        .join(Alert, AlertRun.alert_id == Alert.id)
        .filter(Alert.user_id == user_ctx.user_id, NotificationDelivery.sent_at >= start)
        .group_by(NotificationDelivery.channel)
        .all()
    )

    run_rows = (
        db.query(
            Alert.trigger_channel,
            func.count(AlertRun.id).label("runs_triggered"),
        )
        .join(AlertRun, AlertRun.alert_id == Alert.id)
        .filter(
            Alert.user_id == user_ctx.user_id,
            AlertRun.started_at >= start,
            Alert.trigger_channel.isnot(None),
        )
        .group_by(Alert.trigger_channel)
        .all()
    )
    runs_by_channel = {str(row.trigger_channel): int(row.runs_triggered or 0) for row in run_rows}

    channels: list[dict[str, Any]] = []
    for row in delivery_rows:
        sent = int(row.notifications_sent or 0)
        failed = int(row.notifications_failed or 0)
        channels.append(
            {
                "channel": row.channel,
                "notifications_sent": sent,
                "notifications_failed": failed,
                "delivery_success_rate": _ratio(sent, sent + failed),
                "runs_triggered": int(runs_by_channel.get(row.channel, 0)),
            }
        )

    # Include channels that only have runs and no deliveries in the selected range.
    existing_channels = {item["channel"] for item in channels}
    for channel, run_count in runs_by_channel.items():
        if channel in existing_channels:
            continue
        channels.append(
            {
                "channel": channel,
                "notifications_sent": 0,
                "notifications_failed": 0,
                "delivery_success_rate": 0.0,
                "runs_triggered": run_count,
            }
        )

    channels.sort(
        key=lambda item: (
            item["notifications_sent"] + item["notifications_failed"],
            item["runs_triggered"],
        ),
        reverse=True,
    )

    return {
        "range": range_value,
        "days": days,
        "channels": channels,
    }


@router.get("/activity", response_model=ActivityResponse)
async def get_engagement_activity(
    request: Request,
    range: Literal["7d", "14d", "30d", "60d"] = "7d",
    limit: int = 40,
    db: Session = Depends(get_db),
):
    user_ctx = resolve_user_context(request)
    prune_events_if_due(db)

    range_value = _validate_range(range)
    start = get_range_start(range_value)
    days = parse_range_days(range_value)
    bounded_limit = max(1, min(limit, 100))

    events = (
        db.query(EngagementEvent)
        .filter(EngagementEvent.user_id == user_ctx.user_id, EngagementEvent.created_at >= start)
        .order_by(EngagementEvent.created_at.desc())
        .limit(bounded_limit)
        .all()
    )

    count_rows = (
        db.query(EngagementEvent.event_name, func.count(EngagementEvent.id).label("count"))
        .filter(EngagementEvent.user_id == user_ctx.user_id, EngagementEvent.created_at >= start)
        .group_by(EngagementEvent.event_name)
        .order_by(func.count(EngagementEvent.id).desc())
        .limit(12)
        .all()
    )

    return {
        "range": range_value,
        "days": days,
        "items": [
            {
                "id": event.id,
                "event_name": event.event_name,
                "source": event.source,
                "platform": event.platform,
                "entity_type": event.entity_type,
                "entity_id": event.entity_id,
                "metadata": event.metadata_json or {},
                "created_at": event.created_at,
            }
            for event in events
        ],
        "event_counts": {row.event_name: int(row.count or 0) for row in count_rows},
    }
