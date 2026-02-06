"""
Shared Block Kit builder functions for Mintbot.

Native Slack UI, text-forward, no emoji icons.
"""

import os

APP_URL = os.getenv("APP_URL", "https://mintmine.dev")


def format_frequency(alert: dict) -> str:
    """Human-readable frequency string."""
    freq = alert.get("frequency", "daily")
    time = alert.get("schedule_time", "09:00")

    if freq == "realtime":
        interval = alert.get("schedule_interval_minutes", 15)
        return f"Every {interval}m"
    elif freq == "weekly":
        day = alert.get("schedule_day") or "monday"
        short = day[:3].capitalize()
        return f"Weekly on {short} at {time}"
    else:
        return f"Daily at {time}"


def alert_summary_text(alert: dict) -> str:
    """Single alert as plain mrkdwn text — one compact block."""
    name = alert.get("name", "Unnamed")
    query = alert.get("query", "")
    sources = alert.get("sources", [])
    enabled = alert.get("enabled", True)
    status = "active" if enabled else "paused"
    freq = format_frequency(alert)
    sources_str = ", ".join(sources) if sources else "none"

    return (
        f"*{name}* · {status}\n"
        f"Query: `{query}`\n"
        f"Sources: {sources_str} · {freq}"
    )


def _alert_actions(alert: dict, mode: str | None = None) -> list:
    """Action buttons for an alert row."""
    alert_id = alert.get("id")
    enabled = alert.get("enabled", True)

    elements = []
    if mode == "pause" and enabled:
        elements.append({
            "type": "button",
            "text": {"type": "plain_text", "text": "Pause"},
            "action_id": f"alert_pause:{alert_id}",
        })
    elif mode == "resume" and not enabled:
        elements.append({
            "type": "button",
            "text": {"type": "plain_text", "text": "Resume"},
            "action_id": f"alert_resume:{alert_id}",
        })
    elif mode == "run":
        elements.append({
            "type": "button",
            "text": {"type": "plain_text", "text": "Run now"},
            "action_id": f"alert_run:{alert_id}",
        })
    elif mode is None:
        if enabled:
            elements.append({
                "type": "button",
                "text": {"type": "plain_text", "text": "Pause"},
                "action_id": f"alert_pause:{alert_id}",
            })
        else:
            elements.append({
                "type": "button",
                "text": {"type": "plain_text", "text": "Resume"},
                "action_id": f"alert_resume:{alert_id}",
            })
        elements.append({
            "type": "button",
            "text": {"type": "plain_text", "text": "Run now"},
            "action_id": f"alert_run:{alert_id}",
        })

    elements.append({
        "type": "button",
        "text": {"type": "plain_text", "text": "View"},
        "url": f"{APP_URL}/app/alerts/{alert_id}",
    })

    return elements


def alerts_list_blocks(
    alerts: list,
    title: str = "Your alerts",
    mode: str | None = None,
) -> list:
    """Block Kit blocks for alert lists in DM or slash command."""
    if not alerts:
        return [{
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"No alerts yet. Create one at <{APP_URL}/app/alerts|mintmine.dev>.",
            },
        }]

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": title},
        },
        {
            "type": "context",
            "elements": [{
                "type": "mrkdwn",
                "text": f"{len(alerts)} total",
            }],
        },
        {"type": "divider"},
    ]

    for i, alert in enumerate(alerts[:10]):
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": alert_summary_text(alert)},
        })
        actions = _alert_actions(alert, mode=mode)
        if actions:
            blocks.append({"type": "actions", "elements": actions})
        if i < len(alerts[:10]) - 1:
            blocks.append({"type": "divider"})

    return blocks


def dm_home_blocks() -> list:
    """DM welcome + quick actions."""
    return [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": "Mintbot"},
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    "I can list, pause, resume, or run your alerts. "
                    "Use the buttons below or type a command."
                ),
            },
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "View alerts"},
                    "action_id": "menu_alerts",
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Pause alert"},
                    "action_id": "menu_pause",
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Resume alert"},
                    "action_id": "menu_resume",
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Run alert"},
                    "action_id": "menu_run",
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Settings"},
                    "action_id": "menu_settings",
                },
            ],
        },
        {
            "type": "context",
            "elements": [{
                "type": "mrkdwn",
                "text": "Commands: alerts · pause <name> · resume <name> · run <name> · settings · help",
            }],
        },
    ]


def settings_blocks() -> list:
    """Settings helper blocks for DM."""
    return [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    "Manage channels and alert schedules in Mintmine."
                ),
            },
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Open Mintmine"},
                    "url": f"{APP_URL}/app/alerts",
                }
            ],
        },
    ]


def home_view_blocks(alerts: list | None = None) -> dict:
    """App Home — status + quick commands."""
    alerts = alerts or []
    total = len(alerts)
    active = len([a for a in alerts if a.get("enabled", True)])
    paused = total - active
    preview = alerts[:5]

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": "Mintbot"},
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                    "text": (
                        "Monitor keywords and trends with Mintmine. "
                        "Use the DM tab or /mintbot to manage alerts."
                    ),
            },
        },
        {
            "type": "context",
            "elements": [{
                "type": "mrkdwn",
                "text": f"Total alerts: {total} · Active: {active} · Paused: {paused}",
            }],
        },
        {"type": "divider"},
    ]

    if preview:
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": "*Recent alerts*"},
        })
        for alert in preview:
            blocks.append({
                "type": "section",
                "text": {"type": "mrkdwn", "text": alert_summary_text(alert)},
            })
    else:
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": "No alerts yet."},
        })

    blocks.append({"type": "divider"})
    blocks.append({
        "type": "actions",
        "elements": [
            {
                "type": "button",
                "text": {"type": "plain_text", "text": "Open Mintmine"},
                "url": f"{APP_URL}/app/alerts",
            }
        ],
    })

    return {"type": "home", "blocks": blocks}
