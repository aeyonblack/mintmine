"""Environment-backed Lemon Squeezy configuration."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import os

from app.services.billing.errors import BillingError


def _is_truthy(value: str | None, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off", ""}


def _require_env(key: str) -> str:
    value = os.getenv(key, "").strip()
    if not value:
        raise BillingError(
            "BILLING_NOT_CONFIGURED",
            f"Missing required billing environment variable: {key}",
            status_code=500,
        )
    return value


@dataclass(frozen=True)
class LemonSqueezyConfig:
    api_key: str
    store_id: str
    webhook_secret: str
    app_url: str
    api_base_url: str
    test_mode: bool


@lru_cache(maxsize=1)
def get_lemonsqueezy_config() -> LemonSqueezyConfig:
    environment = os.getenv("ENVIRONMENT", "").strip().lower()
    return LemonSqueezyConfig(
        api_key=_require_env("LEMONSQUEEZY_API_KEY"),
        store_id=_require_env("LEMONSQUEEZY_STORE_ID"),
        webhook_secret=_require_env("LEMONSQUEEZY_WEBHOOK_SECRET"),
        app_url=_require_env("APP_URL").rstrip("/"),
        api_base_url=os.getenv("LEMONSQUEEZY_API_BASE_URL", "https://api.lemonsqueezy.com/v1").rstrip("/"),
        test_mode=_is_truthy(
            os.getenv("LEMONSQUEEZY_TEST_MODE"),
            default=environment != "production",
        ),
    )

