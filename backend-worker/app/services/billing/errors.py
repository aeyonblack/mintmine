"""Billing domain errors and HTTP response helpers."""

from __future__ import annotations

from fastapi.responses import JSONResponse


class BillingError(Exception):
    """Structured billing error surfaced to API clients."""

    def __init__(
        self,
        code: str,
        message: str,
        *,
        status_code: int,
        details: dict[str, object] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}


def billing_error_response(error: BillingError) -> JSONResponse:
    payload: dict[str, object] = {
        "code": error.code,
        "message": error.message,
    }
    if error.details:
        payload["details"] = error.details
    return JSONResponse(status_code=error.status_code, content=payload)

