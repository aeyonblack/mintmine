"""Helpers for resolving public URLs from base + path environment variables."""

from __future__ import annotations

import os


def _normalize_path(path: str) -> str:
    if not path:
        return "/"
    return path if path.startswith("/") else f"/{path}"


def get_public_base_url() -> str | None:
    """
    Resolve the public backend base URL.

    Priority:
    1) NGROK_BASE (development tunnel)
    2) BASE_URL (stable public base)

    Legacy fallbacks are preserved for backwards compatibility.
    """
    return (
        os.getenv("NGROK_BASE")
        or os.getenv("BASE_URL")
        or os.getenv("NGROK_BASE_URL")
        or os.getenv("PUBLIC_BASE_URL")
    )


def build_public_url(path: str, explicit_url: str | None = None) -> str | None:
    """Build full URL from explicit URL or PUBLIC_BASE + path."""
    if explicit_url:
        return explicit_url

    base = get_public_base_url()
    if not base:
        return None

    return f"{base.rstrip('/')}{_normalize_path(path)}"
