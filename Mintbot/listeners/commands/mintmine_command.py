"""
/mintbot slash command with subcommand routing.

Subcommands:
- alerts    — List all alerts
- pause <n> — Pause alert by name
- resume <n> — Resume alert by name
- run       — Run a once-off keyword search
- help      — Show command reference
"""

import logging
import os
import time
from threading import Lock

from slack_bolt import Ack, Respond
from slack_sdk import WebClient

from listeners import api_client
from listeners.blocks import alerts_list_blocks, dm_home_blocks, settings_blocks
from listeners.run_once import (
    build_run_once_modal,
    format_run_once_result,
    parse_modal_metadata,
    parse_run_once_submission,
)

logger = logging.getLogger(__name__)
RUN_IDEMPOTENCY_TTL_MS = int(os.getenv("MINTBOT_RUN_IDEMPOTENCY_TTL_MS", "600000"))
_RUN_IDEMPOTENCY: dict[str, int] = {}
_RUN_IDEMPOTENCY_LOCK = Lock()


def _split_semicolon(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split(";") if part.strip()]


def _run_signature(payload: dict) -> str:
    keywords = [word.lower() for word in _split_semicolon(payload.get("keywords"))[:3]]
    sources = sorted({str(source).strip().lower() for source in payload.get("sources", []) if str(source).strip()})
    subreddits = []
    for subreddit in _split_semicolon(payload.get("subreddits"))[:10]:
        cleaned = subreddit.lower().removeprefix("r/").strip()
        if cleaned:
            subreddits.append(cleaned)
    subreddits = list(dict.fromkeys(subreddits))
    time_range = str(payload.get("time_range") or "week").strip().lower()
    limit = int(payload.get("limit") or 50)
    return f"{';'.join(keywords)}|{','.join(sources)}|{';'.join(subreddits)}|{time_range}|{limit}"


def _prune_run_idempotency(now_ms: int) -> None:
    expired = [key for key, expires_at in _RUN_IDEMPOTENCY.items() if expires_at <= now_ms]
    for key in expired:
        _RUN_IDEMPOTENCY.pop(key, None)


def _reserve_run_idempotency(channel_id: str, user_id: str, signature: str) -> bool:
    now_ms = int(time.time() * 1000)
    key = f"{channel_id or 'dm'}:{user_id or 'unknown'}:{signature.strip().lower()}"

    with _RUN_IDEMPOTENCY_LOCK:
        _prune_run_idempotency(now_ms)
        expires_at = _RUN_IDEMPOTENCY.get(key)
        if expires_at and expires_at > now_ms:
            return False

        _RUN_IDEMPOTENCY[key] = now_ms + RUN_IDEMPOTENCY_TTL_MS
        return True


def _post_run_once_message(
    client: WebClient,
    logger: logging.Logger,
    channel_id: str,
    user_id: str,
    message: str,
) -> None:
    try:
        if channel_id and user_id:
            client.chat_postEphemeral(channel=channel_id, user=user_id, text=message)
            return
    except Exception as exc:
        logger.error(f"Failed to post run-once ephemeral message: {exc}")

    try:
        if user_id:
            dm = client.conversations_open(users=user_id)
            dm_channel = dm.get("channel", {}).get("id")
            if dm_channel:
                client.chat_postMessage(channel=dm_channel, text=message)
                return
    except Exception as exc:
        logger.error(f"Failed to post run-once DM message: {exc}")


def mintmine_command_callback(command: dict, ack: Ack, respond: Respond, client: WebClient):
    ack()

    text = (command.get("text") or "").strip()
    parts = text.split(None, 1)
    subcommand = parts[0].lower() if parts else "help"
    arg = parts[1].strip() if len(parts) > 1 else ""

    try:
        if subcommand == "alerts":
            _handle_alerts(respond)
        elif subcommand == "pause":
            _handle_pause(arg, respond)
        elif subcommand == "resume":
            _handle_resume(arg, respond)
        elif subcommand == "run":
            _handle_run(command, arg, respond, client)
        elif subcommand == "settings":
            _handle_settings(respond)
        else:
            _handle_help(respond)
    except Exception as e:
        logger.error(f"Error handling /mintbot {subcommand}: {e}")
        respond(text=f"Something went wrong: {e}", response_type="ephemeral")


def _handle_alerts(respond: Respond):
    alerts = api_client.get_alerts()
    if alerts is None:
        respond(text="Could not connect to Mintmine backend.", response_type="ephemeral")
        return
    blocks = alerts_list_blocks(alerts, title="Your alerts")
    respond(blocks=blocks, text=f"{len(alerts)} alert(s) found", response_type="ephemeral")


def _handle_pause(name: str, respond: Respond):
    if not name:
        alerts = [a for a in (api_client.get_alerts() or []) if a.get("enabled", True)]
        if not alerts:
            respond(text="No active alerts to pause.", response_type="ephemeral")
            return
        blocks = alerts_list_blocks(alerts, title="Pause an alert", mode="pause")
        respond(blocks=blocks, text="Pause an alert", response_type="ephemeral")
        return
    alert = api_client.find_alert_by_name(name)
    if not alert:
        respond(text=f"No alert found matching \"{name}\"", response_type="ephemeral")
        return
    result = api_client.update_alert(alert["id"], {"enabled": False})
    if result:
        respond(text=f"Paused *{result['name']}*.", response_type="ephemeral")
    else:
        respond(text="Failed to pause alert.", response_type="ephemeral")


def _handle_resume(name: str, respond: Respond):
    if not name:
        alerts = [a for a in (api_client.get_alerts() or []) if not a.get("enabled", True)]
        if not alerts:
            respond(text="No paused alerts to resume.", response_type="ephemeral")
            return
        blocks = alerts_list_blocks(alerts, title="Resume an alert", mode="resume")
        respond(blocks=blocks, text="Resume an alert", response_type="ephemeral")
        return
    alert = api_client.find_alert_by_name(name)
    if not alert:
        respond(text=f"No alert found matching \"{name}\"", response_type="ephemeral")
        return
    result = api_client.update_alert(alert["id"], {"enabled": True})
    if result:
        respond(text=f"Resumed *{result['name']}*.", response_type="ephemeral")
    else:
        respond(text="Failed to resume alert.", response_type="ephemeral")


def _handle_run(command: dict, keywords: str, respond: Respond, client: WebClient):
    trigger_id = command.get("trigger_id")
    if not trigger_id:
        respond(text="Could not open run form. Please try again.", response_type="ephemeral")
        return

    try:
        client.views_open(
            trigger_id=trigger_id,
            view=build_run_once_modal(
                initial_keywords=keywords,
                channel_id=command.get("channel_id"),
                user_id=command.get("user_id"),
            ),
        )
    except Exception as e:
        logger.error(f"Failed to open run modal: {e}")
        respond(text="Failed to open run form.", response_type="ephemeral")


def handle_run_once_view_submission(ack, body: dict, client: WebClient, logger: logging.Logger):
    view = body.get("view") or {}
    payload, errors = parse_run_once_submission(view)

    if errors:
        ack(response_action="errors", errors=errors)
        return

    ack()

    channel_id, user_id = parse_modal_metadata(view)
    signature = _run_signature(payload)

    if not _reserve_run_idempotency(channel_id, user_id, signature):
        _post_run_once_message(
            client,
            logger,
            channel_id,
            user_id,
            "A matching /mintbot run request was just submitted. Wait a few seconds.",
        )
        return

    _post_run_once_message(
        client,
        logger,
        channel_id,
        user_id,
        "Search started. This can take a few minutes on first run while models warm up. "
        "I will post results here when complete.",
    )

    result = api_client.run_once_alert(payload)
    message = format_run_once_result(result)
    _post_run_once_message(client, logger, channel_id, user_id, message)


def _handle_help(respond: Respond):
    blocks = dm_home_blocks()
    respond(blocks=blocks, text="Mintbot help", response_type="ephemeral")


def _handle_settings(respond: Respond):
    blocks = settings_blocks()
    respond(blocks=blocks, text="Mintmine settings", response_type="ephemeral")
