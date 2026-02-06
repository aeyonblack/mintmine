"""
/mintbot slash command with subcommand routing.

Subcommands:
- alerts    — List all alerts
- pause <n> — Pause alert by name
- resume <n> — Resume alert by name
- run <n>   — Run alert by name
- help      — Show command reference
"""

import logging

from slack_bolt import Ack, Respond

from listeners import api_client
from listeners.blocks import alerts_list_blocks, dm_home_blocks, settings_blocks

logger = logging.getLogger(__name__)


def mintmine_command_callback(command: dict, ack: Ack, respond: Respond):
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
            _handle_run(arg, respond)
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


def _handle_run(name: str, respond: Respond):
    if not name:
        alerts = api_client.get_alerts() or []
        if not alerts:
            respond(text="No alerts available to run.", response_type="ephemeral")
            return
        blocks = alerts_list_blocks(alerts, title="Run an alert", mode="run")
        respond(blocks=blocks, text="Run an alert", response_type="ephemeral")
        return
    alert = api_client.find_alert_by_name(name)
    if not alert:
        respond(text=f"No alert found matching \"{name}\"", response_type="ephemeral")
        return
    respond(text=f"Running *{alert['name']}*...", response_type="ephemeral")
    result = api_client.run_alert(alert["id"])
    if result:
        respond(text=result.get("message", "Done."), response_type="ephemeral")
    else:
        respond(text="Failed to run alert.", response_type="ephemeral")


def _handle_help(respond: Respond):
    blocks = dm_home_blocks()
    respond(blocks=blocks, text="Mintbot help", response_type="ephemeral")


def _handle_settings(respond: Respond):
    blocks = settings_blocks()
    respond(blocks=blocks, text="Mintmine settings", response_type="ephemeral")
