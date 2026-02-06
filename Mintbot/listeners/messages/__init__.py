from slack_bolt import App
from slack_sdk import WebClient
import logging

from listeners import api_client
from listeners.blocks import alerts_list_blocks, dm_home_blocks, settings_blocks

logger = logging.getLogger(__name__)


def _is_dm_event(event: dict) -> bool:
    return event.get("channel_type") == "im"


def _clean_text(text: str) -> str:
    cleaned = (text or "").strip()
    if cleaned.startswith("/"):
        cleaned = cleaned[1:]
    return cleaned


def _send_blocks(client: WebClient, channel: str, blocks: list, fallback: str):
    client.chat_postMessage(channel=channel, blocks=blocks, text=fallback)


def _handle_alerts(client: WebClient, channel: str):
    alerts = api_client.get_alerts() or []
    blocks = alerts_list_blocks(alerts, title="Your alerts")
    _send_blocks(client, channel, blocks, f"{len(alerts)} alerts")


def _handle_pause(client: WebClient, channel: str, arg: str):
    if not arg:
        alerts = [a for a in (api_client.get_alerts() or []) if a.get("enabled", True)]
        if not alerts:
            _send_blocks(client, channel, dm_home_blocks(), "No active alerts.")
            return
        blocks = alerts_list_blocks(alerts, title="Pause an alert", mode="pause")
        _send_blocks(client, channel, blocks, "Pause an alert")
        return

    alert = api_client.find_alert_by_name(arg)
    if not alert:
        client.chat_postMessage(channel=channel, text=f"No alert found matching \"{arg}\".")
        return
    result = api_client.update_alert(alert["id"], {"enabled": False})
    if result:
        client.chat_postMessage(channel=channel, text=f"Paused *{result['name']}*.")
    else:
        client.chat_postMessage(channel=channel, text="Failed to pause alert.")


def _handle_resume(client: WebClient, channel: str, arg: str):
    if not arg:
        alerts = [a for a in (api_client.get_alerts() or []) if not a.get("enabled", True)]
        if not alerts:
            _send_blocks(client, channel, dm_home_blocks(), "No paused alerts.")
            return
        blocks = alerts_list_blocks(alerts, title="Resume an alert", mode="resume")
        _send_blocks(client, channel, blocks, "Resume an alert")
        return

    alert = api_client.find_alert_by_name(arg)
    if not alert:
        client.chat_postMessage(channel=channel, text=f"No alert found matching \"{arg}\".")
        return
    result = api_client.update_alert(alert["id"], {"enabled": True})
    if result:
        client.chat_postMessage(channel=channel, text=f"Resumed *{result['name']}*.")
    else:
        client.chat_postMessage(channel=channel, text="Failed to resume alert.")


def _handle_run(client: WebClient, channel: str, arg: str):
    if not arg:
        alerts = api_client.get_alerts() or []
        if not alerts:
            _send_blocks(client, channel, dm_home_blocks(), "No alerts yet.")
            return
        blocks = alerts_list_blocks(alerts, title="Run an alert", mode="run")
        _send_blocks(client, channel, blocks, "Run an alert")
        return

    alert = api_client.find_alert_by_name(arg)
    if not alert:
        client.chat_postMessage(channel=channel, text=f"No alert found matching \"{arg}\".")
        return
    client.chat_postMessage(channel=channel, text=f"Running *{alert['name']}*...")
    result = api_client.run_alert(alert["id"])
    if result:
        client.chat_postMessage(channel=channel, text=result.get("message", "Done."))
    else:
        client.chat_postMessage(channel=channel, text="Failed to run alert.")


def _handle_settings(client: WebClient, channel: str):
    blocks = settings_blocks()
    _send_blocks(client, channel, blocks, "Open Mintmine settings.")


def _handle_help(client: WebClient, channel: str):
    blocks = dm_home_blocks()
    _send_blocks(client, channel, blocks, "Mintbot help")


def handle_message(event: dict, client: WebClient):
    if not _is_dm_event(event):
        return
    if event.get("subtype") == "bot_message" or event.get("bot_id"):
        return

    text = _clean_text(event.get("text", ""))
    if not text:
        _handle_help(client, event["channel"])
        return

    parts = text.split(None, 1)
    command = parts[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""

    if command == "alerts":
        _handle_alerts(client, event["channel"])
    elif command == "pause":
        _handle_pause(client, event["channel"], arg)
    elif command == "resume":
        _handle_resume(client, event["channel"], arg)
    elif command == "run":
        _handle_run(client, event["channel"], arg)
    elif command == "settings":
        _handle_settings(client, event["channel"])
    else:
        _handle_help(client, event["channel"])


def register(app: App):
    @app.event("message")
    def _message_events(event, client: WebClient, logger: logging.Logger):
        try:
            handle_message(event, client)
        except Exception as e:
            logger.error(f"DM handler error: {e}")
