"""
Menu action handlers for Mintbot DM quick actions.
"""

import logging

from slack_sdk import WebClient

from listeners import api_client
from listeners.blocks import alerts_list_blocks, settings_blocks, dm_home_blocks
from listeners.run_once import build_run_once_modal

logger = logging.getLogger(__name__)


def _get_channel(body: dict) -> str:
    return (
        body.get("channel", {}).get("id")
        or body.get("container", {}).get("channel_id", "")
    )


def _send(client: WebClient, channel_id: str, blocks: list, fallback: str):
    if channel_id:
        client.chat_postMessage(channel=channel_id, blocks=blocks, text=fallback)


def handle_menu_alerts(ack, body: dict, client: WebClient, logger: logging.Logger):
    ack()
    channel_id = _get_channel(body)
    alerts = api_client.get_alerts() or []
    blocks = alerts_list_blocks(alerts, title="Your alerts")
    _send(client, channel_id, blocks, f"{len(alerts)} alerts")


def handle_menu_pause(ack, body: dict, client: WebClient, logger: logging.Logger):
    ack()
    channel_id = _get_channel(body)
    alerts = [a for a in (api_client.get_alerts() or []) if a.get("enabled", True)]
    if not alerts:
        _send(client, channel_id, dm_home_blocks(), "No active alerts.")
        return
    blocks = alerts_list_blocks(alerts, title="Pause an alert", mode="pause")
    _send(client, channel_id, blocks, "Pause an alert")


def handle_menu_resume(ack, body: dict, client: WebClient, logger: logging.Logger):
    ack()
    channel_id = _get_channel(body)
    alerts = [a for a in (api_client.get_alerts() or []) if not a.get("enabled", True)]
    if not alerts:
        _send(client, channel_id, dm_home_blocks(), "No paused alerts.")
        return
    blocks = alerts_list_blocks(alerts, title="Resume an alert", mode="resume")
    _send(client, channel_id, blocks, "Resume an alert")


def handle_menu_run(ack, body: dict, client: WebClient, logger: logging.Logger):
    ack()
    trigger_id = body.get("trigger_id")
    if not trigger_id:
        channel_id = _get_channel(body)
        _send(client, channel_id, dm_home_blocks(), "Could not open run form.")
        return

    channel_id = _get_channel(body)
    user_id = body.get("user", {}).get("id")
    try:
        client.views_open(
            trigger_id=trigger_id,
            view=build_run_once_modal(channel_id=channel_id, user_id=user_id),
        )
    except Exception as e:
        logger.error(f"Failed to open run modal from menu action: {e}")
        _send(client, channel_id, dm_home_blocks(), "Failed to open run form.")


def handle_menu_settings(ack, body: dict, client: WebClient, logger: logging.Logger):
    ack()
    channel_id = _get_channel(body)
    blocks = settings_blocks()
    _send(client, channel_id, blocks, "Open Mintmine settings.")
