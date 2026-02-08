"""
Shared helpers for Slack once-off /run workflow.
"""

import json
from typing import Any

RUN_MODAL_CALLBACK_ID = "run_once_modal_submit"
RUN_MAX_TOP_RESULTS = 5

SOURCE_OPTIONS = [
    {"text": {"type": "plain_text", "text": "Reddit"}, "value": "reddit"},
    {"text": {"type": "plain_text", "text": "Hacker News"}, "value": "hackernews"},
    {"text": {"type": "plain_text", "text": "Product Hunt"}, "value": "producthunt"},
]

TIME_RANGE_OPTIONS = [
    {"text": {"type": "plain_text", "text": "Past day"}, "value": "day"},
    {"text": {"type": "plain_text", "text": "Past week"}, "value": "week"},
    {"text": {"type": "plain_text", "text": "Past month"}, "value": "month"},
    {"text": {"type": "plain_text", "text": "Past 3 months"}, "value": "3months"},
    {"text": {"type": "plain_text", "text": "Past 6 months"}, "value": "6months"},
    {"text": {"type": "plain_text", "text": "Past year"}, "value": "year"},
    {"text": {"type": "plain_text", "text": "All time"}, "value": "all"},
]

LIMIT_OPTIONS = [
    {"text": {"type": "plain_text", "text": "Quick (50)"}, "value": "50"},
    {"text": {"type": "plain_text", "text": "Standard (100)"}, "value": "100"},
    {"text": {"type": "plain_text", "text": "Extended (200)"}, "value": "200"},
]


def _metadata(channel_id: str | None, user_id: str | None) -> str:
    return json.dumps({"channel_id": channel_id or "", "user_id": user_id or ""})


def build_run_once_modal(
    initial_keywords: str = "",
    channel_id: str | None = None,
    user_id: str | None = None,
) -> dict[str, Any]:
    return {
        "type": "modal",
        "callback_id": RUN_MODAL_CALLBACK_ID,
        "private_metadata": _metadata(channel_id, user_id),
        "title": {"type": "plain_text", "text": "Run Once-off"},
        "submit": {"type": "plain_text", "text": "Run"},
        "close": {"type": "plain_text", "text": "Cancel"},
        "blocks": [
            {
                "type": "input",
                "block_id": "keywords_input",
                "label": {"type": "plain_text", "text": "Keywords"},
                "element": {
                    "type": "plain_text_input",
                    "action_id": "keywords",
                    "initial_value": initial_keywords,
                    "placeholder": {
                        "type": "plain_text",
                        "text": "coding agents; ai tools; vibe coding",
                    },
                },
                "hint": {
                    "type": "plain_text",
                    "text": "Separate with semicolons. Only first 3 are used.",
                },
            },
            {
                "type": "input",
                "block_id": "sources_input",
                "label": {"type": "plain_text", "text": "Sources"},
                "element": {
                    "type": "multi_static_select",
                    "action_id": "sources",
                    "options": SOURCE_OPTIONS,
                    "initial_options": SOURCE_OPTIONS,
                },
            },
            {
                "type": "input",
                "optional": True,
                "block_id": "subreddits_input",
                "label": {"type": "plain_text", "text": "Subreddits (optional)"},
                "element": {
                    "type": "plain_text_input",
                    "action_id": "subreddits",
                    "placeholder": {
                        "type": "plain_text",
                        "text": "python;programming;MachineLearning",
                    },
                },
                "hint": {
                    "type": "plain_text",
                    "text": "Required if Reddit is selected. Separate with semicolons; first 10 are used.",
                },
            },
            {
                "type": "input",
                "optional": True,
                "block_id": "time_range_input",
                "label": {"type": "plain_text", "text": "Time range"},
                "element": {
                    "type": "static_select",
                    "action_id": "time_range",
                    "options": TIME_RANGE_OPTIONS,
                    "initial_option": TIME_RANGE_OPTIONS[1],  # week
                },
            },
            {
                "type": "input",
                "optional": True,
                "block_id": "limit_input",
                "label": {"type": "plain_text", "text": "Result limit"},
                "element": {
                    "type": "static_select",
                    "action_id": "limit",
                    "options": LIMIT_OPTIONS,
                    "initial_option": LIMIT_OPTIONS[0],  # 50
                },
            },
        ],
    }


def _value(values: dict[str, Any], block_id: str, action_id: str) -> Any:
    return values.get(block_id, {}).get(action_id, {})


def parse_run_once_submission(view: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    values = view.get("state", {}).get("values", {})

    keywords = str(_value(values, "keywords_input", "keywords").get("value") or "").strip()
    sources = [
        option.get("value")
        for option in _value(values, "sources_input", "sources").get("selected_options", [])
        if option.get("value")
    ]
    subreddits = str(_value(values, "subreddits_input", "subreddits").get("value") or "").strip()

    time_option = _value(values, "time_range_input", "time_range").get("selected_option") or {}
    time_range = str(time_option.get("value") or "week")

    limit_option = _value(values, "limit_input", "limit").get("selected_option") or {}
    limit = int(str(limit_option.get("value") or "50"))

    errors: dict[str, str] = {}
    if not keywords:
        errors["keywords_input"] = "Provide at least one keyword."
    if not sources:
        errors["sources_input"] = "Select at least one source."
    if "reddit" in sources and not subreddits:
        errors["subreddits_input"] = "At least one subreddit is required when Reddit is selected."

    payload = {
        "keywords": keywords,
        "sources": list(dict.fromkeys(sources)),
        "subreddits": subreddits or None,
        "time_range": time_range,
        "limit": limit,
        "trigger_channel": "slack",
        "timezone": "UTC",
    }
    return payload, errors


def parse_modal_metadata(view: dict[str, Any]) -> tuple[str, str]:
    raw = view.get("private_metadata") or ""
    if not raw:
        return "", ""
    try:
        parsed = json.loads(raw)
    except Exception:
        return "", ""
    return str(parsed.get("channel_id") or ""), str(parsed.get("user_id") or "")


def format_run_once_result(result: dict[str, Any] | None) -> str:
    if not result:
        return "Failed to execute once-off run."

    lines = [
        result.get("message", "Once-off run completed."),
        f"Results found: {result.get('results_found', 0)}",
        f"Results sent: {result.get('results_sent', 0)}",
    ]

    top_results = result.get("top_results") or []
    if top_results:
        lines.append("")
        lines.append("Top results:")
        for idx, item in enumerate(top_results[:RUN_MAX_TOP_RESULTS], start=1):
            source = item.get("source") or "unknown"
            title = item.get("title") or "Untitled"
            url = item.get("url") or ""
            lines.append(f"{idx}. [{source}] {title}")
            if url:
                lines.append(url)

    alert_url = result.get("alert_url")
    if alert_url:
        lines.append("")
        lines.append(f"View details: {alert_url}")

    return "\n".join(lines)
