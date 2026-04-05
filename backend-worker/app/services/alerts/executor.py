"""
Alert Executor

Executes alert searches and prepares results for notification.

Flow:
1. Load alert configuration from database
2. Run search using existing search pipeline
3. Deduplicate results against alert history
4. Rank and filter results
5. Create AlertRun record
6. Enqueue notification tasks

Design decisions:
- Reuses 100% of existing search infrastructure
- Idempotent: Safe to run same alert multiple times
- Retryable: Celery retries on transient failures
- Tracks execution time for monitoring

Integration with existing code:
- Uses UnifiedSearchRequest from search.py models
- Uses execute_search from search service
- Async/await for I/O-bound operations
"""

from app.celery_app import app
from app.database import SessionLocal
from app.models.alert import Alert, AlertRun, normalize_realtime_interval_minutes
from app.models.user import User
from app.services.alerts.deduplicator import ResultDeduplicator
from app.services.billing.catalog import UsageMetricKey
from app.services.billing.entitlements import enforce_alert_execution
from app.services.billing.errors import BillingError
from app.services.billing.usage_audit import record_metered_usage
from app.services.engagement.events import record_event_safe
from app.services.inbox.service import create_notification
from datetime import datetime, timezone
import logging
import asyncio
import uuid

logger = logging.getLogger(__name__)


@app.task(
    name="app.services.alerts.executor.execute_alert",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def execute_alert(self, alert_id: str):
    """
    Execute an alert: search, deduplicate, enqueue notifications.

    This is the core execution logic for alerts.

    Args:
        alert_id: UUID of alert to execute

    Returns:
        AlertRun ID if successful, None if no new results

    Retry strategy:
    - Transient errors (network, timeouts): Retry 3 times with 60s delay
    - Permanent errors (invalid config): Don't retry, log error

    Notes:
    - This task is idempotent
    - Uses async internally but Celery task is sync
    - Execution time is tracked for monitoring
    """
    # Run async execution in sync Celery task
    return asyncio.run(_execute_alert_async(self, alert_id))


async def _execute_alert_async(celery_task, alert_id: str):
    """
    Async implementation of alert execution.

    Separated from Celery task to allow async/await for I/O operations.
    celery_task may be None when called directly (e.g. from the /test endpoint).
    """
    return await _execute_alert_async_internal(
        celery_task=celery_task,
        alert_id=alert_id,
        force_execute=False,
        enqueue_notifications=True,
    )


async def execute_alert_now(
    alert_id: str,
    force_execute: bool = False,
    enqueue_notifications: bool = True,
):
    """Execute an alert immediately outside Celery scheduling context."""
    return await _execute_alert_async_internal(
        celery_task=None,
        alert_id=alert_id,
        force_execute=force_execute,
        enqueue_notifications=enqueue_notifications,
    )


async def _execute_alert_async_internal(
    celery_task,
    alert_id: str,
    force_execute: bool = False,
    enqueue_notifications: bool = True,
):
    """
    Internal execution entrypoint with behavior flags.

    Args:
        force_execute: Run even if alert.enabled is False.
        enqueue_notifications: Whether to fan out channel notifications.
    """
    db = SessionLocal()
    start_time = datetime.utcnow()

    try:
        # 1. Load alert configuration
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            logger.warning(f"Alert {alert_id} not found")
            return None

        if not alert.enabled and not force_execute:
            logger.info(f"Alert {alert_id} is disabled, skipping execution")
            return None

        user = db.query(User).filter(User.id == alert.user_id).first()
        if user is None:
            logger.warning("Alert %s user %s not found", alert_id, alert.user_id)
            return None

        limit_per_source = alert.filters.get("limit_per_source", 100)
        try:
            limit_per_source = int(limit_per_source)
        except (TypeError, ValueError):
            limit_per_source = 100

        try:
            entitlements = enforce_alert_execution(
                db,
                user,
                mode=alert.mode,
                sources=alert.sources,
                frequency=alert.frequency,
                schedule_interval_minutes=normalize_realtime_interval_minutes(
                    alert.schedule_interval_minutes
                ),
                limit_per_source=limit_per_source,
            )
        except BillingError as exc:
            logger.info("Alert %s execution blocked by billing policy: %s", alert_id, exc.message)
            _create_failed_run(db, alert, exc.message, start_time)
            return None

        logger.info(f"Executing alert {alert_id} ({alert.name})")
        record_event_safe(
            db,
            user_id=alert.user_id,
            event_name="run.started",
            source=alert.trigger_channel or "system",
            platform="backend",
            entity_type="alert",
            entity_id=str(alert.id),
            metadata={"alert_name": alert.name, "is_once_off": bool(alert.is_once_off)},
            commit=True,
        )

        # 2. Run search using existing pipeline
        try:
            if entitlements.subscription is not None and entitlements.plan is not None:
                usage_metadata = {
                    "alert_id": str(alert.id),
                    "frequency": alert.frequency,
                    "sources": alert.sources,
                    "mode": alert.mode,
                    "is_once_off": bool(alert.is_once_off),
                }
                record_metered_usage(
                    db,
                    subscription=entitlements.subscription,
                    plan=entitlements.plan,
                    metric_key=UsageMetricKey.SEARCH_REQUESTS,
                    event_name="search.alert_execution",
                    metadata=usage_metadata,
                )
                record_metered_usage(
                    db,
                    subscription=entitlements.subscription,
                    plan=entitlements.plan,
                    metric_key=UsageMetricKey.ALERT_RUNS,
                    event_name="alert.run_execution",
                    metadata=usage_metadata,
                )
                db.commit()
            search_results = await _run_search(alert)
        except Exception as e:
            logger.error(f"Search failed for alert {alert_id}: {e}")
            _create_failed_run(db, alert, str(e), start_time)
            # Retry on transient errors (only when running inside Celery)
            if celery_task and _is_transient_error(e):
                celery_task.retry(exc=e)
            return None

        if not search_results or len(search_results) == 0:
            logger.info(f"Alert {alert_id}: No results found")
            _create_no_results_run(db, alert, start_time)
            return None

        # 3. Deduplicate results
        deduplicator = ResultDeduplicator(alert)
        new_results = deduplicator.filter_seen(search_results)

        if len(new_results) == 0:
            logger.info(f"Alert {alert_id}: No new results after deduplication")
            _create_no_results_run(db, alert, start_time)
            return None

        # 4. Rank results for notification (top 10 by engagement × recency)
        ranked_for_notify = _rank_results(new_results, max_results=10)

        # 5. Create AlertRun record — persist ALL deduplicated results so the
        #    run-detail view has the full set.  Notifications use only the top-ranked subset.
        execution_time_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        run = AlertRun(
            id=uuid.uuid4(),
            alert_id=alert.id,
            results_found=len(new_results),
            results_sent=len(ranked_for_notify),
            status="success",
            execution_time_ms=execution_time_ms,
            started_at=start_time,
            completed_at=datetime.utcnow(),
        )
        run.results = new_results
        db.add(run)

        # 6. Update alert's deduplication history
        alert.last_result_ids = [r.get("id") for r in new_results[:100]]
        alert.total_results_sent += run.results_sent
        alert.last_run_at = datetime.utcnow()

        db.commit()

        try:
            create_notification(
                db,
                user_id=alert.user_id,
                notification_type="alert_run_completed",
                title=f"Alert run complete: {alert.name}",
                message=(
                    f"{run.results_found} new mention(s) found "
                    f"({run.results_sent} highlighted for notification)."
                ),
                metadata={
                    "alert_id": str(alert.id),
                    "run_id": str(run.id),
                    "results_found": run.results_found,
                    "results_sent": run.results_sent,
                    "trigger_channel": alert.trigger_channel,
                    "is_once_off": bool(alert.is_once_off),
                },
                action_url=f"/home/alerts/{alert.id}/runs/{run.id}",
                action_label="View run",
                dedupe_key=f"alert_run_completed:{run.id}",
                dedupe_window_seconds=0,
            )
        except Exception as notification_error:
            logger.warning(
                "Failed to create in-app completion notification for alert %s run %s: %s",
                alert_id,
                run.id,
                notification_error,
            )

        logger.info(
            "alert_id=%s run_id=%s executed successfully: %s new results, %s to be sent",
            alert_id,
            run.id,
            len(new_results),
            run.results_sent,
        )
        record_event_safe(
            db,
            user_id=alert.user_id,
            event_name="run.completed",
            source=alert.trigger_channel or "system",
            platform="backend",
            entity_type="alert_run",
            entity_id=str(run.id),
            metadata={
                "alert_id": str(alert.id),
                "status": run.status,
                "results_found": run.results_found,
                "results_sent": run.results_sent,
                "execution_time_ms": run.execution_time_ms,
            },
            commit=True,
        )

        # 7. Enqueue notification tasks (one per channel)
        if enqueue_notifications:
            from app.services.alerts.notifier import send_notification

            enabled_channels = alert.get_enabled_channels()
            logger.info(
                "alert_id=%s run_id=%s enabled channels at send time: %s",
                alert_id,
                run.id,
                enabled_channels,
            )

            for channel in enabled_channels:
                logger.info(
                    "alert_id=%s run_id=%s channel=%s platform=%s enqueueing notification task",
                    alert_id,
                    run.id,
                    channel,
                    channel,
                )
                send_notification.delay(
                    alert_id=str(alert.id),
                    run_id=str(run.id),
                    channel=channel,
                    results=ranked_for_notify,
                )
        else:
            logger.info(
                "alert_id=%s run_id=%s notification fan-out skipped (enqueue_notifications=false)",
                alert_id,
                run.id,
            )

        return str(run.id)

    except Exception as e:
        logger.error(f"Alert execution failed for {alert_id}: {e}")
        db.rollback()
        raise

    finally:
        db.close()


async def _run_search(alert: Alert) -> list:
    """
    Run search using existing search pipeline.

    This integrates with the existing search infrastructure,
    reusing all source adapters, parsers, and filters.
    """
    from app.services.search_orchestrator import SearchOrchestrator
    from app.models.search import UnifiedSearchRequest, SearchFilters

    # Build search request from alert config
    filters = SearchFilters(
        time_range=alert.filters.get("time_range", "week"),
        subreddits=alert.filters.get("subreddits", []),
        limit_per_source=alert.filters.get("limit_per_source", 100),
    )

    request = UnifiedSearchRequest(
        query=alert.query,
        sources=alert.sources,
        mode=alert.mode,
        filters=filters,
    )

    # Execute search
    orchestrator = SearchOrchestrator()
    response = await orchestrator.search(request)

    # Serialize Pydantic models to dicts for downstream consumers
    # (deduplicator, ranking, and Celery JSON serialization)
    return [r.model_dump(mode="json") for r in response.results] if response else []


def _rank_results(results: list, max_results: int = 50) -> list:
    """
    Rank results by composite score: engagement * recency.

    Ranking algorithm:
    - Engagement score: log(upvotes + 1) * 0.7 + log(comments + 1) * 0.3
    - Recency boost: Results from last 24h get 1.5x multiplier
    - Quality filter: Remove results with <5 upvotes

    Returns top N results sorted by score.
    """
    import math

    scored_results = []

    for result in results:
        # Base engagement score
        upvotes = result.get("engagement", {}).get("upvotes", 0)
        comments = result.get("engagement", {}).get("comments", 0)

        if upvotes < 5:
            continue  # Filter low-quality results

        engagement_score = math.log(upvotes + 1) * 0.7 + math.log(comments + 1) * 0.3

        # Recency boost
        result_date = result.get("date")
        if result_date:
            if isinstance(result_date, str):
                result_date = datetime.fromisoformat(result_date)
            now = datetime.now(timezone.utc)
            if result_date.tzinfo is None:
                result_date = result_date.replace(tzinfo=timezone.utc)
            age_hours = (now - result_date).total_seconds() / 3600
            recency_multiplier = 1.5 if age_hours < 24 else 1.0
        else:
            recency_multiplier = 1.0

        # Final score
        score = engagement_score * recency_multiplier
        scored_results.append((score, result))

    # Sort by score descending
    scored_results.sort(key=lambda x: x[0], reverse=True)

    # Return top N
    return [r for _, r in scored_results[:max_results]]


def _create_failed_run(db, alert: Alert, error: str, start_time: datetime):
    """Create AlertRun record for failed execution."""
    run = AlertRun(
        id=uuid.uuid4(),
        alert_id=alert.id,
        results_found=0,
        results_sent=0,
        status="error",
        error_message=error[:1000],  # Truncate long errors
        execution_time_ms=int((datetime.utcnow() - start_time).total_seconds() * 1000),
        started_at=start_time,
        completed_at=datetime.utcnow(),
    )
    db.add(run)
    db.commit()
    record_event_safe(
        db,
        user_id=alert.user_id,
        event_name="run.failed",
        source=alert.trigger_channel or "system",
        platform="backend",
        entity_type="alert_run",
        entity_id=str(run.id),
        metadata={
            "alert_id": str(alert.id),
            "status": "error",
            "error_message": error[:300],
            "execution_time_ms": run.execution_time_ms,
        },
        commit=True,
    )
    try:
        create_notification(
            db,
            user_id=alert.user_id,
            notification_type="alert_run_failed",
            title=f"Alert run failed: {alert.name}",
            message=error[:400],
            metadata={
                "alert_id": str(alert.id),
                "run_id": str(run.id),
                "error_message": error[:1000],
            },
            action_url=f"/home/alerts/{alert.id}",
            action_label="View alert",
            dedupe_key=f"alert_run_failed:{alert.id}",
            dedupe_window_seconds=1800,
        )
    except Exception as notification_error:
        logger.warning(
            "Failed to create in-app failure notification for alert %s: %s",
            alert.id,
            notification_error,
        )


def _create_no_results_run(db, alert: Alert, start_time: datetime):
    """Create AlertRun record when no new results found."""
    run = AlertRun(
        id=uuid.uuid4(),
        alert_id=alert.id,
        results_found=0,
        results_sent=0,
        status="no_results",
        execution_time_ms=int((datetime.utcnow() - start_time).total_seconds() * 1000),
        started_at=start_time,
        completed_at=datetime.utcnow(),
    )
    db.add(run)
    db.commit()
    record_event_safe(
        db,
        user_id=alert.user_id,
        event_name="run.completed",
        source=alert.trigger_channel or "system",
        platform="backend",
        entity_type="alert_run",
        entity_id=str(run.id),
        metadata={
            "alert_id": str(alert.id),
            "status": "no_results",
            "results_found": 0,
            "results_sent": 0,
            "execution_time_ms": run.execution_time_ms,
        },
        commit=True,
    )
    try:
        create_notification(
            db,
            user_id=alert.user_id,
            notification_type="alert_run_completed",
            title=f"Alert run complete: {alert.name}",
            message="Run completed with no new mentions this cycle.",
            metadata={
                "alert_id": str(alert.id),
                "run_id": str(run.id),
                "results_found": 0,
                "results_sent": 0,
                "status": "no_results",
                "trigger_channel": alert.trigger_channel,
                "is_once_off": bool(alert.is_once_off),
            },
            action_url=f"/home/alerts/{alert.id}/runs/{run.id}",
            action_label="View run",
            dedupe_key=f"alert_run_completed:{run.id}",
            dedupe_window_seconds=0,
        )
    except Exception as notification_error:
        logger.warning(
            "Failed to create in-app no-results notification for alert %s run %s: %s",
            alert.id,
            run.id,
            notification_error,
        )


def _is_transient_error(error: Exception) -> bool:
    """
    Determine if error is transient (should retry) or permanent.

    Transient: Network errors, timeouts, rate limits
    Permanent: Invalid config, source not found
    """
    error_type = type(error).__name__
    transient_errors = [
        "ConnectionError",
        "Timeout",
        "HTTPError",
        "RequestException",
        "RedisError",
    ]
    return error_type in transient_errors
