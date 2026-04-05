"""
Telegram Webhook Router

Handles inbound Telegram updates and routes commands.
"""

from fastapi import APIRouter, Header, HTTPException
from sqlalchemy import cast, String, or_
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Any
import asyncio
import logging
import os
import time
import uuid

from app.database import SessionLocal
from app.models.alert import Alert
from app.services.alerts.on_demand import RunOnceInput, create_and_execute_once_off
from app.services.telegram.client import TelegramClient
from app.services.telegram.links import (
    get_active_link_by_chat_id,
    upsert_link,
)
from app.services.inbox.service import create_notification

router = APIRouter(prefix="/api/telegram", tags=["telegram"])
logger = logging.getLogger(__name__)


def _parse_default_telegram_user_id() -> uuid.UUID:
    raw = os.getenv("TELEGRAM_DEFAULT_USER_ID", "00000000-0000-0000-0000-000000000000")
    try:
        return uuid.UUID(raw)
    except ValueError:
        logger.warning("Invalid TELEGRAM_DEFAULT_USER_ID configured, falling back to zero UUID")
        return uuid.UUID("00000000-0000-0000-0000-000000000000")


DEFAULT_USER_ID = _parse_default_telegram_user_id()
APP_URL = os.getenv("APP_URL", "https://mintmine.dev")
RUN_SOURCE_ORDER = ["reddit", "hackernews", "producthunt"]
RUN_SOURCE_LABELS = {
    "reddit": "Reddit",
    "hackernews": "Hacker News",
    "producthunt": "Product Hunt",
}
RUN_DRAFTS: dict[str, dict[str, Any]] = {}
RUN_IDEMPOTENCY_TTL_MS = int(os.getenv("MINTBOT_RUN_IDEMPOTENCY_TTL_MS", "600000"))
RUN_IDEMPOTENCY: dict[str, int] = {}
RUN_DEFAULT_TIME_RANGE = "week"
RUN_DEFAULT_LIMIT = 50
RUN_STEP_AWAIT_KEYWORDS = "await_keywords"
RUN_STEP_SELECT_SOURCES = "select_sources"
RUN_STEP_AWAIT_SUBREDDITS = "await_subreddits"


def _format_frequency(alert: Alert) -> str:
    if alert.frequency == "realtime":
        interval = alert.schedule_interval_minutes or 15
        return f"Every {interval}m"
    if alert.frequency == "daily":
        return f"Daily • {alert.schedule_time}"
    if alert.frequency == "weekly":
        day = alert.schedule_day or "monday"
        return f"Weekly • {day[:3].title()} • {alert.schedule_time}"
    return alert.frequency


def _parse_command(text: str) -> tuple[str, str]:
    parts = text.strip().split(" ", 1)
    command = parts[0]
    if "@" in command:
        command = command.split("@", 1)[0]
    args = parts[1].strip() if len(parts) > 1 else ""
    return command.lower(), args


def _split_semicolon(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in str(value).split(";") if part.strip()]


def _normalize_subreddits_text(raw: str | None) -> str:
    cleaned = []
    for subreddit in _split_semicolon(raw)[:10]:
        value = subreddit.lower().removeprefix("r/").strip()
        if value:
            cleaned.append(value)
    deduped = list(dict.fromkeys(cleaned))
    return "; ".join(deduped)


def _new_run_draft() -> dict[str, Any]:
    return {
        "step": RUN_STEP_AWAIT_KEYWORDS,
        "keywords": "",
        "sources": [],
        "subreddits": None,
        "time_range": RUN_DEFAULT_TIME_RANGE,
        "limit": RUN_DEFAULT_LIMIT,
    }


def _build_run_signature(draft: dict[str, Any]) -> str:
    keywords = [word.lower() for word in _split_semicolon(draft.get("keywords"))[:3]]
    sources = sorted(
        {str(source).strip().lower() for source in draft.get("sources", []) if str(source).strip()}
    )
    subreddits = []
    for subreddit in _split_semicolon(draft.get("subreddits"))[:10]:
        cleaned = subreddit.lower().removeprefix("r/").strip()
        if cleaned:
            subreddits.append(cleaned)
    subreddits = list(dict.fromkeys(subreddits))
    time_range = str(draft.get("time_range") or RUN_DEFAULT_TIME_RANGE).strip().lower()
    limit = int(draft.get("limit") or RUN_DEFAULT_LIMIT)
    return f"{';'.join(keywords)}|{','.join(sources)}|{';'.join(subreddits)}|{time_range}|{limit}"


def _prune_run_idempotency(now_ms: int) -> None:
    expired = [key for key, expires_at in RUN_IDEMPOTENCY.items() if expires_at <= now_ms]
    for key in expired:
        RUN_IDEMPOTENCY.pop(key, None)


def _reserve_run_idempotency(chat_id: str, signature: str) -> bool:
    now_ms = int(time.time() * 1000)
    key = f"{chat_id}:{signature.strip().lower()}"
    _prune_run_idempotency(now_ms)
    expires_at = RUN_IDEMPOTENCY.get(key)
    if expires_at and expires_at > now_ms:
        return False
    RUN_IDEMPOTENCY[key] = now_ms + RUN_IDEMPOTENCY_TTL_MS
    return True


def _ensure_run_draft(chat_id: str) -> dict[str, Any] | None:
    draft = RUN_DRAFTS.get(chat_id)
    if not draft:
        return None
    return draft


def _run_sources_keyboard(selected_sources: list[str]) -> dict:
    selected = set(selected_sources)
    rows: list[list[dict[str, str]]] = []
    for source in RUN_SOURCE_ORDER:
        mark = "✅" if source in selected else "⬜"
        rows.append(
            [
                {
                    "text": f"{mark} {RUN_SOURCE_LABELS[source]}",
                    "callback_data": f"runsrc:{source}",
                }
            ]
        )

    rows.append(
        [
            {"text": "Next", "callback_data": "runnext:sources"},
            {"text": "Cancel", "callback_data": "runcancel"},
        ]
    )
    return {"inline_keyboard": rows}


def _format_run_summary(draft: dict[str, Any]) -> str:
    readable_sources = [
        RUN_SOURCE_LABELS.get(source, source.title())
        for source in draft.get("sources", [])
    ]
    subreddits_text = draft.get("subreddits") or "None"
    time_range = "Past week"
    limit = RUN_DEFAULT_LIMIT

    return (
        "Current setup:\n"
        f"Keywords: {draft.get('keywords', '')}\n"
        f"Sources: {', '.join(readable_sources) if readable_sources else 'None'}\n"
        f"Subreddits: {subreddits_text}\n"
        f"Time range: {time_range}\n"
        f"Result limit: {limit}"
    )


def _format_sources_prompt(draft: dict[str, Any]) -> str:
    return (
        "Step 2/3: Select one or more sources.\n"
        "Tap to toggle, then tap Next.\n\n"
        f"{_format_run_summary(draft)}"
    )


def _format_run_once_result(result: dict[str, Any]) -> str:
    lines = [
        result.get("message", "Once-off run completed."),
        f"Keywords: {'; '.join(result.get('keywords', []))}",
        f"Sources: {', '.join(result.get('sources', []))}",
        f"Results found: {result.get('results_found', 0)}",
        f"Results sent: {result.get('results_sent', 0)}",
    ]

    top_results = result.get("top_results") or []
    if top_results:
        lines.append("")
        lines.append("Top results:")
        for idx, item in enumerate(top_results[:5], start=1):
            title = item.get("title") or "Untitled"
            url = item.get("url") or ""
            source = item.get("source") or "unknown"
            lines.append(f"{idx}. [{source}] {title}")
            if url:
                lines.append(url)

    alert_url = result.get("alert_url")
    if alert_url:
        lines.append("")
        lines.append(f"View details: {alert_url}")

    return "\n".join(lines)


async def _send_text(
    client: TelegramClient,
    chat_id: str,
    text: str,
    reply_markup: dict | None = None,
) -> None:
    await client.send_message(chat_id=chat_id, text=text, reply_markup=reply_markup)


async def _run_once_in_background(chat_id: str, payload: RunOnceInput, run_signature: str) -> None:
    client = TelegramClient()
    db = _get_db()
    try:
        result = await create_and_execute_once_off(
            db=db,
            user_id=DEFAULT_USER_ID,
            payload=payload,
            app_url=APP_URL,
        )
        await _send_text(client, chat_id, _format_run_once_result(result))
        logger.info("telegram_run_completed chat_id=%s signature=%s", chat_id, run_signature)
    except ValueError as exc:
        await _send_text(client, chat_id, f"Could not run request: {exc}")
        logger.warning(
            "telegram_run_validation_error chat_id=%s signature=%s error=%s",
            chat_id,
            run_signature,
            exc,
        )
    except Exception as exc:
        await _send_text(client, chat_id, "Something went wrong while running your request.")
        logger.exception(
            "telegram_run_failed chat_id=%s signature=%s error=%s",
            chat_id,
            run_signature,
            exc,
        )
    finally:
        db.close()


async def _start_run_from_draft(
    client: TelegramClient,
    chat_id: str,
    draft: dict[str, Any],
    callback_id: str | None = None,
) -> bool:
    run_signature = _build_run_signature(draft)
    if not _reserve_run_idempotency(chat_id, run_signature):
        if callback_id:
            await client.answer_callback_query(
                callback_id,
                text="A matching run was just submitted. Please wait.",
            )
        else:
            await _send_text(
                client,
                chat_id,
                "A matching run was just submitted. Please wait a few seconds.",
            )
        return False

    payload = RunOnceInput(
        keywords_input=str(draft.get("keywords") or ""),
        sources_input=list(draft.get("sources") or []),
        subreddits_input=draft.get("subreddits"),
        time_range=RUN_DEFAULT_TIME_RANGE,
        limit=RUN_DEFAULT_LIMIT,
        trigger_channel="telegram",
        timezone="UTC",
    )
    RUN_DRAFTS.pop(chat_id, None)

    if callback_id:
        await client.answer_callback_query(callback_id, text="Search started.")

    try:
        await _send_text(
            client,
            chat_id,
            "Search started. This can take a few minutes on first run while models warm up.\n"
            "I will post results here when complete.",
        )
    except Exception as exc:
        logger.warning("telegram_run_start_notice_failed chat_id=%s error=%s", chat_id, exc)

    logger.info("telegram_run_accepted chat_id=%s signature=%s", chat_id, run_signature)
    asyncio.create_task(_run_once_in_background(chat_id, payload, run_signature))
    return True


def _get_db() -> Session:
    return SessionLocal()


@router.post("/webhook")
async def telegram_webhook(
    payload: dict,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
):
    # Optional secret verification
    secret = os.getenv("TELEGRAM_WEBHOOK_SECRET")
    if secret and x_telegram_bot_api_secret_token != secret:
        raise HTTPException(status_code=401, detail="Invalid Telegram secret token")

    callback = payload.get("callback_query")
    if callback:
        data = callback.get("data") or ""
        message = callback.get("message") or {}
        chat = message.get("chat", {})
        chat_id = str(chat.get("id"))
        callback_id = callback.get("id")

        if not chat_id or not data:
            return {"ok": True}

        client = TelegramClient()

        # Require link for actions
        db = _get_db()
        try:
            link = get_active_link_by_chat_id(db, chat_id)
        finally:
            db.close()
        if not link:
            await client.answer_callback_query(callback_id, text="Please /start to link.")
            return {"ok": True}

        action, alert_id = data.split(":", 1) if ":" in data else (data, "")

        if action in ("alert_pause", "alert_resume"):
            db = _get_db()
            try:
                alert = (
                    db.query(Alert)
                    .filter(Alert.user_id == DEFAULT_USER_ID)
                    .filter(Alert.id == alert_id)
                    .first()
                )
                if not alert:
                    await client.answer_callback_query(callback_id, text="Alert not found.")
                    return {"ok": True}

                should_enable = action == "alert_resume"
                if alert.enabled == should_enable:
                    await client.answer_callback_query(
                        callback_id,
                        text="Already resumed." if should_enable else "Already paused.",
                    )
                    return {"ok": True}

                alert.enabled = should_enable
                alert.updated_at = datetime.utcnow()
                db.commit()

                await client.answer_callback_query(
                    callback_id,
                    text="Resumed." if should_enable else "Paused.",
                )
                await _send_text(
                    client,
                    chat_id,
                    f"{'Resumed' if should_enable else 'Paused'} \"{alert.name}\".",
                )
                return {"ok": True}
            finally:
                db.close()

        if action == "alert_run":
            db = _get_db()
            try:
                alert = (
                    db.query(Alert)
                    .filter(Alert.user_id == DEFAULT_USER_ID)
                    .filter(Alert.id == alert_id)
                    .first()
                )
                if not alert:
                    await client.answer_callback_query(callback_id, text="Alert not found.")
                    return {"ok": True}

                from app.services.alerts.executor import execute_alert

                execute_alert.delay(str(alert.id))
                await client.answer_callback_query(callback_id, text="Run queued.")
                await _send_text(client, chat_id, f"Queued \"{alert.name}\" to run now.")
                return {"ok": True}
            finally:
                db.close()

        if action == "runsrc":
            draft = _ensure_run_draft(chat_id)
            if not draft:
                await client.answer_callback_query(
                    callback_id, text="Draft expired. Send /run again."
                )
                return {"ok": True}

            if alert_id not in RUN_SOURCE_ORDER:
                await client.answer_callback_query(callback_id, text="Unknown source.")
                return {"ok": True}

            draft["step"] = RUN_STEP_SELECT_SOURCES
            selected = draft.get("sources", [])
            if alert_id in selected:
                draft["sources"] = [src for src in selected if src != alert_id]
            else:
                draft["sources"] = [*selected, alert_id]

            message_id = message.get("message_id")
            reply_markup = _run_sources_keyboard(draft["sources"])
            text = _format_sources_prompt(draft)
            await client.answer_callback_query(callback_id, text="Updated.")

            if message_id:
                try:
                    await client.edit_message_text(
                        chat_id=chat_id,
                        message_id=int(message_id),
                        text=text,
                        reply_markup=reply_markup,
                    )
                except Exception:
                    await _send_text(client, chat_id, text, reply_markup=reply_markup)
            else:
                await _send_text(client, chat_id, text, reply_markup=reply_markup)
            return {"ok": True}

        if action == "runnext" or action == "runexec":
            draft = _ensure_run_draft(chat_id)
            if not draft:
                await client.answer_callback_query(
                    callback_id, text="Draft expired. Send /run again."
                )
                return {"ok": True}

            if not draft.get("sources"):
                await client.answer_callback_query(
                    callback_id, text="Select at least one source."
                )
                return {"ok": True}

            selected_sources = draft.get("sources", [])
            has_reddit = "reddit" in selected_sources
            if has_reddit:
                draft["step"] = RUN_STEP_AWAIT_SUBREDDITS
                await client.answer_callback_query(callback_id, text="Now send subreddits.")
                await _send_text(
                    client,
                    chat_id,
                    "Step 3/3: Send subreddit names separated by ';'.\n"
                    "At least one subreddit is required when Reddit is selected.\n\n"
                    "Example: python; programming; MachineLearning",
                )
                return {"ok": True}

            draft["subreddits"] = None
            await _start_run_from_draft(client=client, chat_id=chat_id, draft=draft, callback_id=callback_id)
            return {"ok": True}

        if action == "runcancel":
            RUN_DRAFTS.pop(chat_id, None)
            await client.answer_callback_query(callback_id, text="Cancelled.")

            message_id = message.get("message_id")
            if message_id:
                try:
                    await client.edit_message_text(
                        chat_id=chat_id,
                        message_id=int(message_id),
                        text="Once-off run cancelled.",
                    )
                except Exception:
                    await _send_text(client, chat_id, "Once-off run cancelled.")
            else:
                await _send_text(client, chat_id, "Once-off run cancelled.")
            return {"ok": True}

        await client.answer_callback_query(callback_id, text="Unknown action.")
        return {"ok": True}

    message = payload.get("message") or payload.get("edited_message")
    if not message:
        return {"ok": True}

    chat = message.get("chat", {})
    chat_id = str(chat.get("id"))
    text = (message.get("text") or "").strip()

    if not chat_id:
        return {"ok": True}

    client = TelegramClient()
    if not text:
        await _send_text(client, chat_id, "Send /help to see available commands.")
        return {"ok": True}

    command, args = _parse_command(text)

    active_draft = _ensure_run_draft(chat_id)
    if active_draft and not text.startswith("/"):
        step = str(active_draft.get("step") or "")

        if step == RUN_STEP_AWAIT_KEYWORDS:
            keywords_value = text.strip()
            if not _split_semicolon(keywords_value):
                await _send_text(
                    client,
                    chat_id,
                    "Please send at least one keyword.\n"
                    "Use semicolons between keywords (first 3 are used).\n"
                    "Example: coding agents; ai tools; vibe coding",
                )
                return {"ok": True}

            active_draft["keywords"] = keywords_value
            active_draft["step"] = RUN_STEP_SELECT_SOURCES
            await _send_text(
                client,
                chat_id,
                _format_sources_prompt(active_draft),
                reply_markup=_run_sources_keyboard(active_draft.get("sources", [])),
            )
            return {"ok": True}

        if step == RUN_STEP_AWAIT_SUBREDDITS:
            subreddits_value = _normalize_subreddits_text(text)
            if not subreddits_value:
                await _send_text(
                    client,
                    chat_id,
                    "Please send at least one subreddit.\n"
                    "Example: python; programming; MachineLearning",
                )
                return {"ok": True}

            active_draft["subreddits"] = subreddits_value
            await _start_run_from_draft(client=client, chat_id=chat_id, draft=active_draft)
            return {"ok": True}

        if step == RUN_STEP_SELECT_SOURCES:
            await _send_text(
                client,
                chat_id,
                "Use the source buttons to continue, then tap Next.\n"
                "Or send /run to restart.",
            )
            return {"ok": True}

    # Link on /start
    if command == "/start":
        db = _get_db()
        try:
            username = (message.get("from") or {}).get("username")
            link = upsert_link(
                db,
                user_id=DEFAULT_USER_ID,
                chat_id=chat_id,
                chat_type=chat.get("type"),
                username=username,
            )
            create_notification(
                db,
                user_id=DEFAULT_USER_ID,
                notification_type="channel_linked",
                title="Telegram chat linked",
                message=(
                    f"Connected Telegram chat {link.chat_id}"
                    + (f" (@{link.username})" if link.username else "")
                    + "."
                ),
                metadata={
                    "channel": "telegram",
                    "chat_id": link.chat_id,
                    "chat_type": link.chat_type,
                    "username": link.username,
                },
                action_url="/home/alerts",
                action_label="View alerts",
                dedupe_key=f"channel_linked:telegram:{link.chat_id}",
                dedupe_window_seconds=300,
            )
        finally:
            db.close()

        await _send_text(
            client,
            chat_id,
            "You're connected.\n\nUse /alerts to view alerts or /run to trigger a search.",
        )
        return {"ok": True}

    # Require link for other commands
    db = _get_db()
    try:
        link = get_active_link_by_chat_id(db, chat_id)
    finally:
        db.close()
    if not link:
        await _send_text(
            client,
            chat_id,
            "Please /start to link your Mintmine account before using commands.",
        )
        return {"ok": True}

    # /help
    if command == "/help":
        await _send_text(
            client,
            chat_id,
            "Commands:\n"
            "/alerts - view active alerts\n"
            "/run - start a guided once-off search\n"
            "/pause <alert_id|name> - pause an alert\n"
            "/resume <alert_id|name> - resume an alert\n"
            "/settings - notification preferences",
        )
        return {"ok": True}

    # /alerts
    if command == "/alerts":
        db = _get_db()
        try:
            alerts = (
                db.query(Alert)
                .filter(Alert.user_id == DEFAULT_USER_ID)
                .order_by(Alert.created_at.desc())
                .limit(10)
                .all()
            )
        finally:
            db.close()

        if not alerts:
            await _send_text(client, chat_id, "No alerts yet. Create one in the web app.")
            return {"ok": True}

        lines = ["Your alerts (latest 10):"]
        for idx, alert in enumerate(alerts, start=1):
            status = " (paused)" if not alert.enabled else ""
            short_id = str(alert.id)[:8]
            lines.append(
                f"{idx}) {alert.name} — {_format_frequency(alert)}{status} (id: {short_id})"
            )
        lines.append("")
        lines.append("To pause or resume: /pause or /resume")
        lines.append("Optional: /pause <alert id|name> or /resume <alert id|name>")
        await _send_text(client, chat_id, "\n".join(lines))
        return {"ok": True}

    # /pause and /resume
    if command in ("/pause", "/resume"):
        if not args:
            db = _get_db()
            try:
                base_query = db.query(Alert).filter(Alert.user_id == DEFAULT_USER_ID)
                if command == "/pause":
                    base_query = base_query.filter(Alert.enabled == True)
                else:
                    base_query = base_query.filter(Alert.enabled == False)

                alerts = (
                    base_query.order_by(Alert.created_at.desc())
                    .limit(10)
                    .all()
                )
            finally:
                db.close()

            if not alerts:
                await _send_text(
                    client,
                    chat_id,
                    "No alerts to pause." if command == "/pause" else "No alerts to resume.",
                )
                return {"ok": True}

            keyboard: list[list[dict]] = []
            for alert in alerts:
                action = "alert_pause" if command == "/pause" else "alert_resume"
                keyboard.append(
                    [
                        {
                            "text": f"{alert.name[:24]}",
                            "callback_data": f"{action}:{alert.id}",
                        }
                    ]
                )

            await _send_text(
                client,
                chat_id,
                "Select an alert to pause:" if command == "/pause" else "Select an alert to resume:",
                reply_markup={"inline_keyboard": keyboard},
            )
            return {"ok": True}

        db = _get_db()
        try:
            alert_query = db.query(Alert).filter(Alert.user_id == DEFAULT_USER_ID)
            alert = None
            try:
                alert_uuid = uuid.UUID(args)
                alert = alert_query.filter(Alert.id == alert_uuid).first()
            except Exception:
                alert = (
                    alert_query.filter(
                        or_(
                            cast(Alert.id, String).ilike(f"{args}%"),
                            Alert.name.ilike(f"%{args}%"),
                        )
                    )
                    .first()
                )
            if not alert:
                await _send_text(
                    client,
                    chat_id,
                    "Alert not found. Use /alerts to see valid IDs or names.",
                )
                return {"ok": True}

            alert.enabled = command == "/resume"
            alert.updated_at = datetime.utcnow()
            db.commit()
            await _send_text(
                client,
                chat_id,
                f"{'Resumed' if alert.enabled else 'Paused'} \"{alert.name}\".",
            )
            return {"ok": True}
        finally:
            db.close()

    # /run (once-off setup wizard)
    if command == "/run":
        RUN_DRAFTS[chat_id] = _new_run_draft()
        await _send_text(
            client,
            chat_id,
            "Let's set up your once-off search.\n"
            "Step 1/3: Send your keywords separated by ';' (first 3 are used).\n"
            "Time range is fixed to past week and result limit is fixed to Quick (50).\n\n"
            "Example: coding agents; ai tools; vibe coding",
        )
        return {"ok": True}

    # /settings
    if command == "/settings":
        await _send_text(
            client,
            chat_id,
            "Telegram alerts are enabled for this chat. "
            "Manage channels and frequency in the web app.",
        )
        return {"ok": True}

    # Default fallback
    if text.startswith("/"):
        await _send_text(client, chat_id, "Unknown command. Use /help to see options.")
    return {"ok": True}
