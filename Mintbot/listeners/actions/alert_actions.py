"""
Action handlers for buttons in notification messages.

Notification messages include Pause/Resume, Run Again, and View All buttons.
These handlers process those interactions and respond ephemerally.
"""

import logging

from slack_sdk import WebClient

from listeners import api_client

logger = logging.getLogger(__name__)


def _parse_alert_id(action: dict) -> str:
    """Extract alert_id from action_id like 'alert_pause:uuid'."""
    action_id = action.get("action_id", "")
    parts = action_id.split(":", 1)
    return parts[1] if len(parts) > 1 else ""


def _get_channel(body: dict) -> str:
    return (
        body.get("channel", {}).get("id")
        or body.get("container", {}).get("channel_id", "")
    )


def _is_dm(body: dict) -> bool:
    channel_id = _get_channel(body)
    if channel_id.startswith("D"):
        return True
    if body.get("channel", {}).get("name") == "directmessage":
        return True
    return body.get("channel", {}).get("type") == "im"


def _post_reply(client: WebClient, body: dict, user_id: str, text: str):
    channel_id = _get_channel(body)
    if not channel_id:
        return
    if _is_dm(body):
        client.chat_postMessage(channel=channel_id, text=text)
    else:
        client.chat_postEphemeral(channel=channel_id, user=user_id, text=text)


def handle_alert_pause(ack, body: dict, client: WebClient, logger: logging.Logger):
    ack()
    action = body.get("actions", [{}])[0]
    alert_id = _parse_alert_id(action)
    user_id = body.get("user", {}).get("id", "")

    result = api_client.update_alert(alert_id, {"enabled": False})
    name = result["name"] if result else "alert"
    _post_reply(client, body, user_id, f"Paused *{name}*.")


def handle_alert_resume(ack, body: dict, client: WebClient, logger: logging.Logger):
    ack()
    action = body.get("actions", [{}])[0]
    alert_id = _parse_alert_id(action)
    user_id = body.get("user", {}).get("id", "")

    result = api_client.update_alert(alert_id, {"enabled": True})
    name = result["name"] if result else "alert"
    _post_reply(client, body, user_id, f"Resumed *{name}*.")


def handle_alert_run(ack, body: dict, client: WebClient, logger: logging.Logger):
    ack()
    action = body.get("actions", [{}])[0]
    alert_id = _parse_alert_id(action)
    user_id = body.get("user", {}).get("id", "")

    result = api_client.run_alert(alert_id)
    message = result.get("message", "Done.") if result else "Failed to run alert."
    _post_reply(client, body, user_id, message)


def handle_notif_view(ack, body: dict, logger: logging.Logger):
    """Ack-only handler for URL buttons to prevent Slack 'action didn't work' errors."""
    ack()
