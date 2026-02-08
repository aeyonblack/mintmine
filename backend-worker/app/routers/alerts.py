"""
Alerts API Router

REST API endpoints for managing alerts.

Endpoints:
- POST   /api/alerts              Create new alert
- GET    /api/alerts              List user's alerts
- GET    /api/alerts/{id}         Get alert details
- PUT    /api/alerts/{id}         Update alert
- DELETE /api/alerts/{id}         Delete alert
- GET    /api/alerts/{id}/runs    Get alert execution history
- POST   /api/alerts/{id}/test    Test alert (run immediately)

Authorization:
- All endpoints require authentication
- Users can only access their own alerts
- TODO: Add JWT auth middleware

Request validation:
- Pydantic models ensure valid inputs
- Custom validators for complex rules
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.lib.user_context import resolve_user_context
from app.models.alert import Alert, AlertRun, NotificationDelivery
from app.services.alerts.on_demand import RunOnceInput, create_and_execute_once_off
from pydantic import BaseModel, Field, validator, field_serializer
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime, timedelta
import uuid
import pytz
import os


WEEKDAY_MAP: Dict[str, int] = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}


def _parse_schedule_time(value: Optional[str]) -> tuple[int, int]:
    """Parse schedule_time (HH:MM 24h) into hour, minute."""
    if not value:
        return 9, 0

    parts = value.split(":")
    if len(parts) != 2:
        raise ValueError("schedule_time must be in HH:MM 24h format")

    hour = int(parts[0])
    minute = int(parts[1])

    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        raise ValueError("schedule_time must be in HH:MM 24h format")

    return hour, minute


def _parse_schedule_day(value: Optional[str]) -> Optional[int]:
    """Parse weekday string into 0-6 index (Monday=0)."""
    if not value:
        return None
    key = value.lower().strip()
    if key not in WEEKDAY_MAP:
        raise ValueError("schedule_day must be a valid weekday name")
    return WEEKDAY_MAP[key]

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


def _get_user_alert(db: Session, alert_id: str, user_id: uuid.UUID) -> Alert | None:
    return (
        db.query(Alert)
        .filter(Alert.id == alert_id, Alert.user_id == user_id)
        .first()
    )


# ==================== Request/Response Models ====================


class AlertCreate(BaseModel):
    """Request model for creating alert."""

    name: str = Field(..., min_length=1, max_length=255)
    query: str = Field(..., min_length=1)
    sources: List[str] = Field(..., min_items=1)
    mode: str = Field(default="keyword", pattern="^(keyword|conversation|review_mining)$")
    frequency: str = Field(default="daily", pattern="^(daily|weekly|realtime)$")
    schedule_time: Optional[str] = Field(
        default="09:00",
        description="Time of day in HH:MM (24h)",
        pattern="^([01]\\d|2[0-3]):[0-5]\\d$",
    )
    schedule_day: Optional[Literal[
        "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"
    ]] = Field(
        default="monday",
        description="Day of week for weekly alerts",
    )
    schedule_interval_minutes: Optional[int] = Field(
        default=15,
        description="Realtime interval in minutes (15/30/45/60)",
    )
    filters: Optional[Dict] = Field(default_factory=dict)
    email_enabled: bool = Field(default=True)
    telegram_enabled: bool = Field(default=False)
    whatsapp_enabled: bool = Field(default=False)
    slack_enabled: bool = Field(default=False)
    discord_enabled: bool = Field(default=False)
    is_once_off: bool = Field(default=False)
    trigger_channel: Optional[Literal["telegram", "slack", "discord", "web"]] = Field(default=None)
    timezone: str = Field(default="UTC")

    @validator("sources")
    def validate_sources(cls, v):
        valid_sources = ["reddit", "hackernews", "twitter", "producthunt"]
        for source in v:
            if source not in valid_sources:
                raise ValueError(f"Invalid source: {source}")
        return v

    @validator("schedule_time")
    def validate_schedule_time(cls, v):
        _parse_schedule_time(v)
        return v

    @validator("schedule_day")
    def validate_schedule_day(cls, v, values):
        frequency = values.get("frequency")
        if frequency == "weekly" and not v:
            raise ValueError("schedule_day is required for weekly alerts")
        if v:
            _parse_schedule_day(v)
        return v

    @validator("schedule_interval_minutes")
    def validate_schedule_interval_minutes(cls, v):
        if v is None:
            return 15
        if v not in (15, 30, 45, 60):
            raise ValueError("schedule_interval_minutes must be 15, 30, 45, or 60")
        return v

    @validator("timezone")
    def validate_timezone(cls, v):
        try:
            pytz.timezone(v)
        except Exception:
            raise ValueError("Invalid timezone")
        return v


class AlertUpdate(BaseModel):
    """Request model for updating alert."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    query: Optional[str] = Field(None, min_length=1)
    sources: Optional[List[str]] = None
    frequency: Optional[str] = Field(None, pattern="^(daily|weekly|realtime)$")
    schedule_time: Optional[str] = Field(
        default=None,
        description="Time of day in HH:MM (24h)",
        pattern="^([01]\\d|2[0-3]):[0-5]\\d$",
    )
    schedule_day: Optional[Literal[
        "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"
    ]] = None
    schedule_interval_minutes: Optional[int] = None
    filters: Optional[Dict] = None
    enabled: Optional[bool] = None
    email_enabled: Optional[bool] = None
    telegram_enabled: Optional[bool] = None
    whatsapp_enabled: Optional[bool] = None
    slack_enabled: Optional[bool] = None
    discord_enabled: Optional[bool] = None
    timezone: Optional[str] = None

    @validator("schedule_time")
    def validate_schedule_time(cls, v):
        if v is None:
            return v
        _parse_schedule_time(v)
        return v

    @validator("schedule_day")
    def validate_schedule_day(cls, v):
        if v is None:
            return v
        _parse_schedule_day(v)
        return v

    @validator("timezone")
    def validate_timezone(cls, v):
        if v is None:
            return v
        try:
            pytz.timezone(v)
        except Exception:
            raise ValueError("Invalid timezone")
        return v

    @validator("schedule_interval_minutes")
    def validate_schedule_interval_minutes(cls, v):
        if v is None:
            return v
        if v not in (15, 30, 45, 60):
            raise ValueError("schedule_interval_minutes must be 15, 30, 45, or 60")
        return v


class AlertResponse(BaseModel):
    """Response model for alert."""

    id: Any  # Will be serialized to str
    user_id: Any  # Will be serialized to str
    name: str
    query: str
    sources: List[str]
    mode: str
    frequency: str
    schedule_time: str
    schedule_day: Optional[str] = None
    schedule_interval_minutes: int
    filters: Dict
    enabled: bool
    is_once_off: bool
    trigger_channel: Optional[str] = None
    email_enabled: bool
    telegram_enabled: bool
    whatsapp_enabled: bool
    slack_enabled: bool
    discord_enabled: bool
    next_run_at: datetime
    last_run_at: Optional[datetime]
    total_results_sent: int
    created_at: datetime
    updated_at: datetime

    @field_serializer('id', 'user_id')
    def serialize_uuid(self, value: Any) -> str:
        """Convert UUID to string for JSON serialization."""
        return str(value)

    class Config:
        from_attributes = True


class AlertRunResponse(BaseModel):
    """Response model for alert run."""

    id: Any
    alert_id: Any
    results_found: int
    results_sent: int
    status: str
    error_message: Optional[str] = None
    execution_time_ms: Optional[int] = None
    started_at: datetime
    completed_at: Optional[datetime] = None

    @field_serializer('id', 'alert_id')
    def serialize_uuid(self, value: Any) -> str:
        return str(value)

    class Config:
        from_attributes = True


class AllRunsRunResponse(AlertRunResponse):
    """AlertRunResponse with the parent alert's name attached."""

    alert_name: str


class NotificationDeliveryResponse(BaseModel):
    """Response model for notification delivery."""

    id: Any
    alert_run_id: Any
    channel: str
    status: str
    error_message: Optional[str] = None
    provider_id: Optional[str] = None
    sent_at: Optional[datetime] = None

    @field_serializer('id', 'alert_run_id')
    def serialize_uuid(self, value: Any) -> str:
        return str(value)

    class Config:
        from_attributes = True


class RunOnceRequest(BaseModel):
    keywords: str = Field(..., min_length=1, max_length=500)
    sources: List[str] = Field(..., min_items=1)
    subreddits: Optional[str] = Field(default=None, max_length=500)
    time_range: Literal["day", "week", "month", "3months", "6months", "year", "all"] = Field(
        default="week"
    )
    limit: int = Field(default=50, ge=1, le=500)
    trigger_channel: Literal["telegram", "slack", "discord"] = Field(...)
    timezone: str = Field(default="UTC")

    @validator("sources")
    def validate_run_once_sources(cls, v):
        if not v:
            raise ValueError("Please select at least one source")
        return v


# ==================== Endpoints ====================


@router.post("", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
async def create_alert(alert: AlertCreate, request: Request, db: Session = Depends(get_db)):
    """
    Create a new alert.

    Body:
        {
          "name": "SaaS tool mentions",
          "query": "best project management tools",
          "sources": ["reddit", "hackernews"],
          "frequency": "daily",
          "email_enabled": true
        }

    Returns:
        Created alert with ID and next_run_at
    """
    user_ctx = resolve_user_context(request)

    schedule_hour, schedule_minute = _parse_schedule_time(alert.schedule_time)
    schedule_weekday = _parse_schedule_day(alert.schedule_day) if alert.frequency == "weekly" else None
    schedule_interval = alert.schedule_interval_minutes or 15

    # Create alert
    new_alert = Alert(
        id=uuid.uuid4(),
        user_id=user_ctx.user_id,
        name=alert.name,
        query=alert.query,
        sources=alert.sources,
        mode=alert.mode,
        frequency=alert.frequency,
        filters=alert.filters,
        enabled=True,
        is_once_off=alert.is_once_off,
        trigger_channel=alert.trigger_channel,
        email_enabled=alert.email_enabled,
        telegram_enabled=alert.telegram_enabled,
        whatsapp_enabled=alert.whatsapp_enabled,
        slack_enabled=alert.slack_enabled,
        discord_enabled=alert.discord_enabled,
        timezone=alert.timezone,
        schedule_hour=schedule_hour,
        schedule_minute=schedule_minute,
        schedule_weekday=schedule_weekday,
        schedule_interval_minutes=schedule_interval,
        next_run_at=datetime.utcnow(),  # Will be calculated
    )

    # Calculate next run
    new_alert.next_run_at = new_alert.calculate_next_run()

    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)

    return new_alert


@router.get("", response_model=List[AlertResponse])
async def list_alerts(
    request: Request,
    enabled_only: bool = False,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """
    List user's alerts.

    Query params:
        - enabled_only: Only return enabled alerts
        - skip: Pagination offset
        - limit: Max results (default 100)

    Returns:
        List of alerts sorted by created_at desc
    """
    user_ctx = resolve_user_context(request)
    query = db.query(Alert).filter(Alert.user_id == user_ctx.user_id)

    if enabled_only:
        query = query.filter(Alert.enabled == True)

    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()

    return alerts


@router.get("/runs", response_model=List[AllRunsRunResponse])
async def get_all_runs(
    request: Request,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """
    Get runs across every alert owned by the current user, newest first.

    Each item includes the parent alert's name so the frontend can label
    rows without a second request.
    """
    user_ctx = resolve_user_context(request)

    rows = (
        db.query(AlertRun, Alert.name)
        .join(Alert, AlertRun.alert_id == Alert.id)
        .filter(Alert.user_id == user_ctx.user_id)
        .order_by(AlertRun.started_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": run.id,
            "alert_id": run.alert_id,
            "alert_name": name,
            "results_found": run.results_found,
            "results_sent": run.results_sent,
            "status": run.status,
            "error_message": run.error_message,
            "execution_time_ms": run.execution_time_ms,
            "started_at": run.started_at,
            "completed_at": run.completed_at,
        }
        for run, name in rows
    ]


@router.post("/run-once")
async def run_once_alert(
    request: Request,
    payload: RunOnceRequest,
    db: Session = Depends(get_db),
):
    """
    Create and execute a once-off keyword alert immediately.

    Used by chat integrations (Telegram / Slack / Discord) for on-demand runs.
    """
    user_ctx = resolve_user_context(request)
    app_url = os.getenv("APP_URL", "https://mintmine.dev")

    try:
        return await create_and_execute_once_off(
            db=db,
            user_id=user_ctx.user_id,
            payload=RunOnceInput(
                keywords_input=payload.keywords,
                sources_input=payload.sources,
                subreddits_input=payload.subreddits,
                time_range=payload.time_range,
                limit=payload.limit,
                trigger_channel=payload.trigger_channel,
                timezone=payload.timezone,
            ),
            app_url=app_url,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: str, request: Request, db: Session = Depends(get_db)):
    """
    Get alert by ID.

    Returns:
        Alert details including next_run_at and stats
    """
    user_ctx = resolve_user_context(request)
    alert = _get_user_alert(db, alert_id, user_ctx.user_id)

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return alert


@router.put("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: str, updates: AlertUpdate, request: Request, db: Session = Depends(get_db)
):
    """
    Update alert configuration.

    Body (all fields optional):
        {
          "name": "New name",
          "frequency": "weekly",
          "enabled": false
        }

    Returns:
        Updated alert
    """
    user_ctx = resolve_user_context(request)
    alert = _get_user_alert(db, alert_id, user_ctx.user_id)

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # Update fields
    update_data = updates.dict(exclude_unset=True)

    # Handle schedule updates (time/day)
    schedule_time = update_data.pop("schedule_time", None)
    if schedule_time is not None:
        schedule_hour, schedule_minute = _parse_schedule_time(schedule_time)
        alert.schedule_hour = schedule_hour
        alert.schedule_minute = schedule_minute

    schedule_day = update_data.pop("schedule_day", None)
    if schedule_day is not None:
        alert.schedule_weekday = _parse_schedule_day(schedule_day)

    schedule_interval = update_data.pop("schedule_interval_minutes", None)
    if schedule_interval is not None:
        alert.schedule_interval_minutes = schedule_interval

    for field, value in update_data.items():
        setattr(alert, field, value)

    # Recalculate next run if frequency changed
    if (
        "frequency" in update_data
        or "enabled" in update_data
        or schedule_time is not None
        or schedule_day is not None
        or "timezone" in update_data
        or schedule_interval is not None
    ):
        if alert.enabled:
            if alert.frequency != "weekly":
                alert.schedule_weekday = None
            alert.next_run_at = alert.calculate_next_run()

    alert.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(alert)

    return alert


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_alert(alert_id: str, request: Request, db: Session = Depends(get_db)):
    """
    Delete alert permanently.

    Associated runs and deliveries are removed via cascade.
    """
    user_ctx = resolve_user_context(request)
    alert = _get_user_alert(db, alert_id, user_ctx.user_id)

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    db.delete(alert)
    db.commit()

    return None


@router.get("/{alert_id}/runs", response_model=List[AlertRunResponse])
async def get_alert_runs(
    request: Request,
    alert_id: str,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """
    Get execution history for alert.

    Query params:
        - skip: Pagination offset
        - limit: Max results (default 50)

    Returns:
        List of alert runs sorted by started_at desc
    """
    # Verify alert exists
    user_ctx = resolve_user_context(request)
    alert = _get_user_alert(db, alert_id, user_ctx.user_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # Get runs
    runs = (
        db.query(AlertRun)
        .filter(AlertRun.alert_id == alert_id)
        .order_by(AlertRun.started_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return runs


@router.get(
    "/{alert_id}/runs/{run_id}/deliveries",
    response_model=List[NotificationDeliveryResponse],
)
async def get_run_deliveries(
    alert_id: str, run_id: str, request: Request, db: Session = Depends(get_db)
):
    """
    Get notification deliveries for a specific run.

    Returns:
        List of notification deliveries (email, telegram, etc.)
    """
    # Verify alert exists
    user_ctx = resolve_user_context(request)
    alert = _get_user_alert(db, alert_id, user_ctx.user_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # Get deliveries
    deliveries = (
        db.query(NotificationDelivery)
        .filter(NotificationDelivery.alert_run_id == run_id)
        .order_by(NotificationDelivery.sent_at.desc())
        .all()
    )

    return deliveries


@router.get("/{alert_id}/runs/{run_id}/results")
async def get_run_results(
    alert_id: str, run_id: str, request: Request, db: Session = Depends(get_db)
):
    """
    Get search results for a specific alert run.

    Returns the persisted NormalizedResult list that was produced
    when the run executed. Empty list if results were not persisted.
    """
    # Verify alert exists
    user_ctx = resolve_user_context(request)
    alert = _get_user_alert(db, alert_id, user_ctx.user_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # Verify run exists and belongs to this alert
    run = (
        db.query(AlertRun)
        .filter(AlertRun.id == run_id, AlertRun.alert_id == alert_id)
        .first()
    )
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    return run.results or []


CLEAR_PERIODS = {
    "7d": 7,
    "30d": 30,
    "90d": 90,
}


@router.delete("/{alert_id}/runs", status_code=status.HTTP_204_NO_CONTENT)
async def clear_run_history(
    request: Request,
    alert_id: str,
    period: str = "30d",
    db: Session = Depends(get_db),
):
    """
    Clear run history for an alert within a time window.

    Query params:
        - period: How far back to clear.  Valid values: 7d, 30d, 90d.

    Deletes matching AlertRun rows; child NotificationDelivery rows
    are removed automatically via CASCADE on the foreign key.
    """
    if period not in CLEAR_PERIODS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid period '{period}'. Must be one of: {list(CLEAR_PERIODS.keys())}",
        )

    user_ctx = resolve_user_context(request)
    alert = _get_user_alert(db, alert_id, user_ctx.user_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    cutoff = datetime.utcnow() - timedelta(days=CLEAR_PERIODS[period])

    db.query(AlertRun).filter(
        AlertRun.alert_id == alert_id,
        AlertRun.started_at <= cutoff,
    ).delete(synchronize_session="fetch")

    db.commit()
    return None


@router.post("/{alert_id}/test")
async def test_alert(alert_id: str, request: Request, db: Session = Depends(get_db)):
    """
    Test alert by executing it immediately (synchronous).

    Runs the full search → deduplicate → persist pipeline in-line so
    the caller gets the result right away without needing a Celery worker.

    Returns:
        {"message": "...", "alert_id": "...", "run_id": "..." | null}
    """
    user_ctx = resolve_user_context(request)
    alert = _get_user_alert(db, alert_id, user_ctx.user_id)

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    from app.services.alerts.executor import execute_alert_now

    run_id = await execute_alert_now(str(alert.id), force_execute=True, enqueue_notifications=True)

    return {
        "message": "Alert executed successfully" if run_id else "Alert executed — no new results",
        "alert_id": str(alert.id),
        "run_id": run_id,
    }
