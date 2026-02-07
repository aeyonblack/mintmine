"""
Telegram Webhook Router

Handles inbound Telegram updates and routes commands.
"""

from fastapi import APIRouter, Header, HTTPException
from sqlalchemy import cast, String, or_
from sqlalchemy.orm import Session
from datetime import datetime
import os

from app.database import SessionLocal
from app.lib.user_context import resolve_user_context
from app.models.alert import Alert
from app.services.telegram.client import TelegramClient
from app.services.telegram.links import (
    get_active_link_by_chat_id,
    upsert_link,
)

router = APIRouter(prefix="/api/telegram", tags=["telegram"])

DEFAULT_USER_ID = resolve_user_context().user_id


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


async def _send_text(
    client: TelegramClient,
    chat_id: str,
    text: str,
    reply_markup: dict | None = None,
) -> None:
    await client.send_message(chat_id=chat_id, text=text, reply_markup=reply_markup)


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

    # Link on /start
    if command == "/start":
        db = _get_db()
        try:
            username = (message.get("from") or {}).get("username")
            upsert_link(
                db,
                user_id=DEFAULT_USER_ID,
                chat_id=chat_id,
                chat_type=chat.get("type"),
                username=username,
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
            "/run <keywords> - run an on-demand search\n"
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

    # /run (stub for now)
    if command == "/run":
        if not args:
            await _send_text(
                client,
                chat_id,
                "Send /run <keywords separated by ;> to trigger a search.\n"
                "Example: /run ai coding agents; claude code; vscode extensions",
            )
        else:
            await _send_text(
                client,
                chat_id,
                "Got it. On-demand search is coming soon in this channel. "
                "For now, use the web app to run searches.",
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
