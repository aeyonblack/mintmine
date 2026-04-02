"""Lemon Squeezy API client."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from app.models.user import User
from app.services.billing.config import get_lemonsqueezy_config
from app.services.billing.errors import BillingError


JSONAPI_HEADERS = {
    "Accept": "application/vnd.api+json",
    "Content-Type": "application/vnd.api+json",
}


@dataclass(frozen=True)
class CheckoutCreateResult:
    checkout_id: str
    checkout_url: str


class LemonSqueezyClient:
    def __init__(self) -> None:
        self.config = get_lemonsqueezy_config()

    async def _request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        headers = {
            **JSONAPI_HEADERS,
            "Authorization": f"Bearer {self.config.api_key}",
        }
        url = f"{self.config.api_base_url}{path}"
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.request(method, url, headers=headers, json=json)
        except httpx.RequestError as exc:
            raise BillingError(
                "BILLING_PROVIDER_UNAVAILABLE",
                "Lemon Squeezy is unavailable right now.",
                status_code=503,
            ) from exc

        if response.status_code >= 400:
            message = "Billing provider request failed."
            details: dict[str, object] = {"provider_status_code": response.status_code}
            try:
                body = response.json()
                if isinstance(body, dict):
                    errors = body.get("errors")
                    if isinstance(errors, list) and errors:
                        first_error = errors[0]
                        if isinstance(first_error, dict):
                            message = str(first_error.get("detail") or first_error.get("title") or message)
                    details["provider_body"] = body
            except ValueError:
                details["provider_body"] = response.text

            raise BillingError(
                "BILLING_PROVIDER_ERROR",
                message,
                status_code=502,
                details=details,
            )

        payload = response.json()
        if not isinstance(payload, dict):
            raise BillingError(
                "BILLING_PROVIDER_ERROR",
                "Lemon Squeezy returned an invalid response.",
                status_code=502,
            )
        return payload

    async def create_checkout(
        self,
        *,
        variant_id: str,
        user: User,
        success_url: str,
        cancel_url: str,
        plan_slug: str,
        billing_period: str,
    ) -> CheckoutCreateResult:
        checkout_data: dict[str, Any] = {
            "email": user.email or "",
            "custom": {
                "user_id": str(user.id),
                "plan_slug": plan_slug,
                "billing_period": billing_period,
                "cancel_path": cancel_url,
            },
        }
        display_name = user.preferred_name or user.full_name
        if display_name:
            checkout_data["name"] = display_name

        payload = {
            "data": {
                "type": "checkouts",
                "attributes": {
                    "product_options": {
                        "redirect_url": success_url,
                        "receipt_button_text": "Return to MintMine",
                        "receipt_link_url": success_url,
                    },
                    "checkout_options": {
                        "dark": True,
                        "logo": False,
                        "media": False,
                    },
                    "checkout_data": checkout_data,
                    "test_mode": self.config.test_mode,
                },
                "relationships": {
                    "store": {
                        "data": {
                            "type": "stores",
                            "id": self.config.store_id,
                        }
                    },
                    "variant": {
                        "data": {
                            "type": "variants",
                            "id": str(variant_id),
                        }
                    },
                },
            }
        }
        body = await self._request("POST", "/checkouts", json=payload)
        data = body.get("data") if isinstance(body.get("data"), dict) else {}
        attributes = data.get("attributes") if isinstance(data.get("attributes"), dict) else {}
        checkout_url = attributes.get("url")
        checkout_id = data.get("id")
        if not checkout_url or not checkout_id:
            raise BillingError(
                "BILLING_PROVIDER_ERROR",
                "Lemon Squeezy did not return a checkout URL.",
                status_code=502,
            )
        return CheckoutCreateResult(checkout_id=str(checkout_id), checkout_url=str(checkout_url))

    async def get_customer_portal_url(self, provider_customer_id: str) -> str:
        body = await self._request("GET", f"/customers/{provider_customer_id}")
        data = body.get("data") if isinstance(body.get("data"), dict) else {}
        attributes = data.get("attributes") if isinstance(data.get("attributes"), dict) else {}
        urls = attributes.get("urls") if isinstance(attributes.get("urls"), dict) else {}
        portal_url = urls.get("customer_portal")
        if not portal_url:
            raise BillingError(
                "BILLING_PORTAL_UNAVAILABLE",
                "Customer portal URL is not available for this account.",
                status_code=404,
            )
        return str(portal_url)
