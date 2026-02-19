"""Runtime environment validation helpers."""

from __future__ import annotations

import os


def _is_truthy(value: str | None, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off", ""}


def _check_required(required: list[str], missing: list[str]) -> None:
    for key in required:
        if not os.getenv(key):
            missing.append(key)


def validate_runtime_env(process_name: str = "api") -> None:
    """
    Fail fast when critical integration env vars are missing.

    Set STRICT_ENV_VALIDATION=0 to disable in local experiments.
    """
    if not _is_truthy(os.getenv("STRICT_ENV_VALIDATION"), default=True):
        return

    missing: list[str] = []

    # Public URL composition guardrail for OAuth/connect links.
    if not (os.getenv("NGROK_BASE") or os.getenv("BASE_URL")):
        missing.append("NGROK_BASE|BASE_URL")

    # MVP channels currently wired and expected to work.
    _check_required(
        [
            "RESEND_API_KEY",
            "ALERT_FROM_EMAIL",
            "TELEGRAM_BOT_TOKEN",
            "SLACK_CLIENT_ID",
            "SLACK_CLIENT_SECRET",
            "SLACK_REDIRECT_PATH",
            "SLACK_CONNECT_PATH",
            "DISCORD_CLIENT_ID",
            "DISCORD_PUBLIC_KEY",
            "DISCORD_BOT_TOKEN",
            "DISCORD_REDIRECT_PATH",
            "DISCORD_CONNECT_PATH",
            "MINTBOT_DISCORD_SHARED_SECRET",
        ],
        missing,
    )

    # Auth provider configuration for protected API mode.
    if _is_truthy(os.getenv("AUTH_ENFORCE"), default=True):
        _check_required(
            [
                "SUPABASE_URL",
                "SUPABASE_PUBLISHABLE_KEY",
            ],
            missing,
        )

    if missing:
        formatted = ", ".join(sorted(set(missing)))
        raise RuntimeError(
            f"[{process_name}] missing required environment configuration: {formatted}"
        )
