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


def _has_any(keys: list[str]) -> bool:
    return any(bool(os.getenv(key)) for key in keys)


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

    # Email delivery is live for launch. Other connectors are optional until released.
    _check_required(
        [
            "RESEND_API_KEY",
            "ALERT_FROM_EMAIL",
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

    _check_required(["APP_URL"], missing)

    billing_keys = [
        "LEMONSQUEEZY_API_KEY",
        "LEMONSQUEEZY_STORE_ID",
        "LEMONSQUEEZY_WEBHOOK_SECRET",
        "LEMONSQUEEZY_BUILDER_PRODUCT_ID",
        "LEMONSQUEEZY_BUILDER_MONTHLY_VARIANT_ID",
        "LEMONSQUEEZY_PRO_PRODUCT_ID",
        "LEMONSQUEEZY_PRO_MONTHLY_VARIANT_ID",
    ]
    if _has_any(billing_keys):
        _check_required(billing_keys, missing)

    if missing:
        formatted = ", ".join(sorted(set(missing)))
        raise RuntimeError(
            f"[{process_name}] missing required environment configuration: {formatted}"
        )
