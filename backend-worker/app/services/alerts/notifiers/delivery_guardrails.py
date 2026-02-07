"""Shared retry/timeout guardrails for outbound notification delivery."""

from __future__ import annotations

import asyncio
import logging
import os
from typing import Awaitable, Callable, TypeVar

from app.services.alerts.notifiers.base import (
    PermanentNotificationError,
    TransientNotificationError,
)

logger = logging.getLogger(__name__)
T = TypeVar("T")


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = int(raw)
        return value if value > 0 else default
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = float(raw)
        return value if value > 0 else default
    except ValueError:
        return default


def get_provider_timeout_seconds() -> float:
    return _env_float("ALERT_PROVIDER_TIMEOUT_SECONDS", 15.0)


def get_provider_max_attempts() -> int:
    return _env_int("ALERT_PROVIDER_MAX_ATTEMPTS", 3)


def get_provider_backoff_seconds() -> float:
    return _env_float("ALERT_PROVIDER_BACKOFF_SECONDS", 0.75)


async def run_with_retry(operation_name: str, operation: Callable[[], Awaitable[T]]) -> T:
    """
    Run an async provider operation with timeout + exponential backoff retry.

    Retries:
    - TransientNotificationError
    - asyncio.TimeoutError
    - Unknown exceptions (treated as transient)
    """
    attempts = get_provider_max_attempts()
    timeout_s = get_provider_timeout_seconds()
    backoff_s = get_provider_backoff_seconds()

    last_error: Exception | None = None

    for attempt in range(1, attempts + 1):
        try:
            return await asyncio.wait_for(operation(), timeout=timeout_s)
        except PermanentNotificationError:
            raise
        except asyncio.TimeoutError as exc:
            last_error = TransientNotificationError(
                f"{operation_name} timed out after {timeout_s:.1f}s"
            )
            logger.warning(
                "%s transient failure (%s/%s): timeout",
                operation_name,
                attempt,
                attempts,
            )
        except TransientNotificationError as exc:
            last_error = exc
            logger.warning(
                "%s transient failure (%s/%s): %s",
                operation_name,
                attempt,
                attempts,
                exc,
            )
        except Exception as exc:  # pragma: no cover - safety net for provider clients
            last_error = TransientNotificationError(str(exc))
            logger.warning(
                "%s unexpected failure (%s/%s): %s",
                operation_name,
                attempt,
                attempts,
                exc,
            )

        if attempt == attempts:
            break

        delay = backoff_s * (2 ** (attempt - 1))
        await asyncio.sleep(delay)

    if isinstance(last_error, Exception):
        raise last_error

    raise TransientNotificationError(f"{operation_name} failed without an error message")
