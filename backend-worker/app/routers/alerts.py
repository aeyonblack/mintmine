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

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.alert import Alert, AlertRun, NotificationDelivery
from pydantic import BaseModel, Field, validator, field_serializer
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import uuid

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


# ==================== Request/Response Models ====================


class AlertCreate(BaseModel):
    """Request model for creating alert."""

    name: str = Field(..., min_length=1, max_length=255)
    query: str = Field(..., min_length=1)
    sources: List[str] = Field(..., min_items=1)
    mode: str = Field(default="keyword", pattern="^(keyword|conversation|review_mining)$")
    frequency: str = Field(default="daily", pattern="^(daily|weekly|realtime)$")
    filters: Optional[Dict] = Field(default_factory=dict)
    email_enabled: bool = Field(default=True)
    telegram_enabled: bool = Field(default=False)
    whatsapp_enabled: bool = Field(default=False)
    timezone: str = Field(default="UTC")

    @validator("sources")
    def validate_sources(cls, v):
        valid_sources = ["reddit", "hackernews", "twitter", "producthunt"]
        for source in v:
            if source not in valid_sources:
                raise ValueError(f"Invalid source: {source}")
        return v


class AlertUpdate(BaseModel):
    """Request model for updating alert."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    query: Optional[str] = Field(None, min_length=1)
    sources: Optional[List[str]] = None
    frequency: Optional[str] = Field(None, pattern="^(daily|weekly|realtime)$")
    filters: Optional[Dict] = None
    enabled: Optional[bool] = None
    email_enabled: Optional[bool] = None
    telegram_enabled: Optional[bool] = None
    whatsapp_enabled: Optional[bool] = None


class AlertResponse(BaseModel):
    """Response model for alert."""

    id: Any  # Will be serialized to str
    user_id: Any  # Will be serialized to str
    name: str
    query: str
    sources: List[str]
    mode: str
    frequency: str
    filters: Dict
    enabled: bool
    email_enabled: bool
    telegram_enabled: bool
    whatsapp_enabled: bool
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


# ==================== Endpoints ====================


@router.post("", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
async def create_alert(alert: AlertCreate, db: Session = Depends(get_db)):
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
    # TODO: Get user_id from JWT token
    user_id = "00000000-0000-0000-0000-000000000000"  # Placeholder

    # Create alert
    new_alert = Alert(
        id=uuid.uuid4(),
        user_id=uuid.UUID(user_id),
        name=alert.name,
        query=alert.query,
        sources=alert.sources,
        mode=alert.mode,
        frequency=alert.frequency,
        filters=alert.filters,
        enabled=True,
        email_enabled=alert.email_enabled,
        telegram_enabled=alert.telegram_enabled,
        whatsapp_enabled=alert.whatsapp_enabled,
        timezone=alert.timezone,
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
    # TODO: Get user_id from JWT token
    user_id = "00000000-0000-0000-0000-000000000000"

    query = db.query(Alert).filter(Alert.user_id == user_id)

    if enabled_only:
        query = query.filter(Alert.enabled == True)

    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()

    return alerts


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: str, db: Session = Depends(get_db)):
    """
    Get alert by ID.

    Returns:
        Alert details including next_run_at and stats
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # TODO: Verify user owns this alert

    return alert


@router.put("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: str, updates: AlertUpdate, db: Session = Depends(get_db)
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
    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # TODO: Verify user owns this alert

    # Update fields
    update_data = updates.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(alert, field, value)

    # Recalculate next run if frequency changed
    if "frequency" in update_data or "enabled" in update_data:
        if alert.enabled:
            alert.next_run_at = alert.calculate_next_run()

    alert.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(alert)

    return alert


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_alert(alert_id: str, db: Session = Depends(get_db)):
    """
    Delete alert permanently.

    Associated runs and deliveries are removed via cascade.
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # TODO: Verify user owns this alert

    db.delete(alert)
    db.commit()

    return None


@router.get("/{alert_id}/runs", response_model=List[AlertRunResponse])
async def get_alert_runs(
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
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # TODO: Verify user owns this alert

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
    alert_id: str, run_id: str, db: Session = Depends(get_db)
):
    """
    Get notification deliveries for a specific run.

    Returns:
        List of notification deliveries (email, telegram, etc.)
    """
    # Verify alert exists
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # TODO: Verify user owns this alert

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
    alert_id: str, run_id: str, db: Session = Depends(get_db)
):
    """
    Get search results for a specific alert run.

    Returns the persisted NormalizedResult list that was produced
    when the run executed. Empty list if results were not persisted.
    """
    # Verify alert exists
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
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

    alert = db.query(Alert).filter(Alert.id == alert_id).first()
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
async def test_alert(alert_id: str, db: Session = Depends(get_db)):
    """
    Test alert by executing it immediately (synchronous).

    Runs the full search → deduplicate → persist pipeline in-line so
    the caller gets the result right away without needing a Celery worker.

    Returns:
        {"message": "...", "alert_id": "...", "run_id": "..." | null}
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # TODO: Verify user owns this alert

    from app.services.alerts.executor import _execute_alert_async

    run_id = await _execute_alert_async(None, str(alert.id))

    return {
        "message": "Alert executed successfully" if run_id else "Alert executed — no new results",
        "alert_id": str(alert.id),
        "run_id": run_id,
    }
