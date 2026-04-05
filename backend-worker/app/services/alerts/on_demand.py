"""On-demand once-off alert execution for channel commands."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Iterable
import uuid

from sqlalchemy.orm import Session

from app.models.alert import Alert, AlertRun
from app.services.alerts.executor import execute_alert_now, _rank_results
from app.services.engagement.events import record_event_safe


ALLOWED_SOURCES = {"reddit", "hackernews", "producthunt"}
ALLOWED_TIME_RANGES = {"day", "week", "month", "3months", "6months", "year", "all"}
ALLOWED_TRIGGER_CHANNELS = {"telegram", "slack", "discord"}


@dataclass(frozen=True)
class RunOnceInput:
    keywords_input: str
    sources_input: list[str]
    subreddits_input: str | None = None
    time_range: str = "week"
    limit: int = 50
    trigger_channel: str = "discord"
    timezone: str = "UTC"


def _split_semicolon(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(";") if item.strip()]


def _dedupe_keep_order(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        out.append(item)
    return out


def normalize_keywords(raw: str) -> list[str]:
    keywords = _dedupe_keep_order(_split_semicolon(raw))
    return keywords[:3]


def normalize_subreddits(raw: str | None) -> list[str]:
    parsed = []
    for sub in _split_semicolon(raw):
        s = sub.lower().removeprefix("r/").strip()
        if s:
            parsed.append(s)
    return _dedupe_keep_order(parsed)[:10]


def normalize_sources(raw_sources: list[str]) -> list[str]:
    expanded: list[str] = []
    for entry in raw_sources:
        for source in str(entry).split(","):
            clean = source.strip().lower()
            if clean:
                expanded.append(clean)
    sources = _dedupe_keep_order(expanded)
    invalid = [s for s in sources if s not in ALLOWED_SOURCES]
    if invalid:
        raise ValueError(f"Invalid source(s): {', '.join(invalid)}")
    return sources


def _channel_flags(trigger_channel: str) -> dict[str, bool]:
    return {
        "email_enabled": False,
        "telegram_enabled": trigger_channel == "telegram",
        "whatsapp_enabled": False,
        "slack_enabled": trigger_channel == "slack",
        "discord_enabled": trigger_channel == "discord",
    }


def _build_alert_name(keywords: list[str]) -> str:
    if not keywords:
        return "Once-off Run"
    joined = "; ".join(keywords)
    return f"Once-off: {joined}"[:255]


async def create_and_execute_once_off(
    db: Session,
    user_id: uuid.UUID,
    payload: RunOnceInput,
    app_url: str,
) -> dict:
    try:
        keywords = normalize_keywords(payload.keywords_input)
        if not keywords:
            raise ValueError("Please provide at least one keyword.")

        sources = normalize_sources(payload.sources_input)
        if not sources:
            raise ValueError("Please select at least one source.")

        trigger_channel = payload.trigger_channel.strip().lower()
        if trigger_channel not in ALLOWED_TRIGGER_CHANNELS:
            raise ValueError("Invalid trigger_channel. Expected one of: telegram, slack, discord.")

        time_range = payload.time_range.strip().lower()
        if time_range not in ALLOWED_TIME_RANGES:
            raise ValueError("Invalid time_range.")

        limit = max(1, min(int(payload.limit), 500))
        subreddits = normalize_subreddits(payload.subreddits_input)
        if "reddit" in sources and not subreddits:
            raise ValueError("At least one subreddit is required when Reddit is selected.")

        record_event_safe(
            db,
            user_id=user_id,
            event_name="channel.run_started",
            source=trigger_channel,
            platform=trigger_channel,
            entity_type="run_once_request",
            metadata={
                "keywords": keywords,
                "sources": sources,
                "subreddits": subreddits,
                "time_range": time_range,
                "limit": limit,
            },
            commit=True,
        )

        query = "; ".join(keywords)
        alert = Alert(
            id=uuid.uuid4(),
            user_id=user_id,
            name=_build_alert_name(keywords),
            query=query,
            sources=sources,
            mode="keyword",
            frequency="realtime",
            filters={
                "time_range": time_range,
                "subreddits": subreddits,
                "min_engagement": 1,
                "limit_per_source": limit,
            },
            enabled=False,
            is_once_off=True,
            trigger_channel=trigger_channel,
            timezone=payload.timezone or "UTC",
            schedule_hour=9,
            schedule_minute=0,
            schedule_weekday=None,
            schedule_interval_minutes=60,
            next_run_at=datetime.utcnow(),
            **_channel_flags(trigger_channel),
        )

        db.add(alert)
        db.commit()
        db.refresh(alert)

        run_id = await execute_alert_now(
            alert_id=str(alert.id),
            force_execute=True,
            enqueue_notifications=False,
        )

        run = None
        if run_id:
            run = db.query(AlertRun).filter(AlertRun.id == run_id).first()
        if run is None:
            run = (
                db.query(AlertRun)
                .filter(AlertRun.alert_id == alert.id)
                .order_by(AlertRun.started_at.desc())
                .first()
            )

        top_results: list[dict] = []
        if run and run.results:
            top_results = _rank_results(run.results, max_results=5)

        top_preview = []
        for item in top_results[:5]:
            top_preview.append(
                {
                    "title": item.get("title") or item.get("thread_title") or "Untitled",
                    "source": item.get("source"),
                    "url": item.get("url"),
                    "engagement": item.get("engagement", {}),
                }
            )

        record_event_safe(
            db,
            user_id=user_id,
            event_name="channel.run_completed",
            source=trigger_channel,
            platform=trigger_channel,
            entity_type="alert_run",
            entity_id=str(run.id) if run else None,
            metadata={
                "alert_id": str(alert.id),
                "results_found": run.results_found if run else 0,
                "results_sent": run.results_sent if run else 0,
            },
            commit=True,
        )

        return {
            "message": "Once-off run completed."
            if run_id
            else "Once-off run completed with no new results.",
            "alert_id": str(alert.id),
            "run_id": str(run.id) if run else None,
            "alert_url": f"{app_url.rstrip('/')}/home/alerts/{alert.id}",
            "keywords": keywords,
            "sources": sources,
            "subreddits": subreddits,
            "time_range": time_range,
            "limit": limit,
            "results_found": run.results_found if run else 0,
            "results_sent": run.results_sent if run else 0,
            "top_results": top_preview,
        }
    except Exception as exc:
        safe_trigger_channel = (
            payload.trigger_channel.strip().lower()
            if payload.trigger_channel
            else "system"
        )
        record_event_safe(
            db,
            user_id=user_id,
            event_name="channel.run_failed",
            source=safe_trigger_channel,
            platform=safe_trigger_channel,
            entity_type="run_once_request",
            metadata={"error": str(exc)[:300]},
            commit=True,
        )
        raise
