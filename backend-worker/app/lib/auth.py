"""Authentication helpers and request verification for backend APIs."""

from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
import hashlib
import json
import os
import time
from threading import Lock
from typing import Any
import uuid

import httpx
from fastapi import HTTPException, Request, status


@dataclass(frozen=True)
class AuthPrincipal:
    """Verified identity resolved from Supabase auth."""

    user_id: uuid.UUID
    email: str | None
    full_name: str | None
    preferred_name: str | None
    avatar_url: str | None
    session_id: str | None
    token_fingerprint: str
    provider: str
    provider_user_id: str
    raw_user: dict[str, Any]


_TOKEN_CACHE: dict[str, tuple[float, AuthPrincipal]] = {}
_TOKEN_CACHE_LOCK = Lock()

_PUBLIC_API_PREFIXES: tuple[str, ...] = (
    "/api/health",
    "/api/telegram/webhook",
    "/api/slack/oauth/callback",
    "/api/discord/oauth/callback",
    "/api/webhooks/lemonsqueezy",
)


def _is_truthy(value: str | None, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off", ""}


def is_auth_enforced() -> bool:
    """Return whether request auth middleware should enforce bearer auth."""
    return _is_truthy(os.getenv("AUTH_ENFORCE"), default=True)


def _token_cache_ttl_seconds() -> float:
    raw = os.getenv("AUTH_TOKEN_CACHE_TTL_SECONDS", "60").strip() or "60"
    try:
        parsed = float(raw)
    except ValueError:
        parsed = 60.0
    return max(1.0, parsed)


def _supabase_timeout_seconds() -> float:
    raw = os.getenv("AUTH_SUPABASE_TIMEOUT_SECONDS", "5").strip() or "5"
    try:
        parsed = float(raw)
    except ValueError:
        parsed = 5.0
    return max(1.0, parsed)


def _get_allowed_google_domains() -> set[str]:
    raw = os.getenv("AUTH_ALLOWED_GOOGLE_DOMAINS", "")
    parts = [chunk.strip().lower() for chunk in raw.replace(";", ",").split(",")]
    return {part for part in parts if part}


def _enforce_google_domain_allowlist(email: str | None) -> None:
    allowed_domains = _get_allowed_google_domains()
    if not allowed_domains:
        return

    if not email or "@" not in email:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Email domain not allowed")

    domain = email.rsplit("@", 1)[-1].lower().strip()
    if domain not in allowed_domains:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Email domain not allowed")


def _extract_provider_identity(payload: dict[str, Any]) -> tuple[str, str]:
    app_metadata = payload.get("app_metadata") or {}
    provider = str(app_metadata.get("provider") or "google")

    identities = payload.get("identities") if isinstance(payload.get("identities"), list) else []
    provider_identity: dict[str, Any] | None = None

    for identity in identities:
        if not isinstance(identity, dict):
            continue
        if str(identity.get("provider") or "") == provider:
            provider_identity = identity
            break

    if provider_identity is None:
        for identity in identities:
            if isinstance(identity, dict):
                provider_identity = identity
                provider = str(identity.get("provider") or provider)
                break

    provider_user_id = ""
    if provider_identity:
        identity_data = provider_identity.get("identity_data") or {}
        provider_user_id = str(
            identity_data.get("sub")
            or provider_identity.get("id")
            or payload.get("id")
            or ""
        )

    if not provider_user_id:
        provider_user_id = str(payload.get("id") or "")

    return provider, provider_user_id


def _decode_jwt_claims_without_verify(token: str) -> dict[str, Any]:
    """
    Decode JWT payload claims without signature verification.

    We only use this for non-security metadata (session display/tracking keys).
    Auth validity is still enforced by Supabase introspection.
    """
    parts = token.split(".")
    if len(parts) != 3:
        return {}

    payload_segment = parts[1]
    padded = payload_segment + "=" * (-len(payload_segment) % 4)
    try:
        decoded = base64.urlsafe_b64decode(padded.encode("utf-8"))
        claims = json.loads(decoded.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, binascii.Error, json.JSONDecodeError):
        return {}

    if not isinstance(claims, dict):
        return {}
    return claims


def _extract_session_id_from_token(token: str) -> str | None:
    claims = _decode_jwt_claims_without_verify(token)
    for key in ("session_id", "sid"):
        value = claims.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _token_fingerprint(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _principal_from_supabase_user(payload: dict[str, Any], token: str) -> AuthPrincipal:
    user_id_raw = payload.get("id")
    if not user_id_raw:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid auth token")

    try:
        user_id = uuid.UUID(str(user_id_raw))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid auth token") from exc

    user_metadata = payload.get("user_metadata") or {}
    email = payload.get("email")
    full_name = user_metadata.get("full_name") or user_metadata.get("name")
    preferred_name = user_metadata.get("preferred_name") or user_metadata.get("given_name")
    avatar_url = user_metadata.get("avatar_url") or user_metadata.get("picture")

    provider, provider_user_id = _extract_provider_identity(payload)
    if provider.lower().strip() != "google":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Authentication provider not allowed",
        )

    principal = AuthPrincipal(
        user_id=user_id,
        email=str(email) if email else None,
        full_name=str(full_name) if full_name else None,
        preferred_name=str(preferred_name) if preferred_name else None,
        avatar_url=str(avatar_url) if avatar_url else None,
        session_id=_extract_session_id_from_token(token),
        token_fingerprint=_token_fingerprint(token),
        provider=provider,
        provider_user_id=provider_user_id,
        raw_user=payload,
    )

    _enforce_google_domain_allowlist(principal.email)
    return principal


def _cache_get(token: str) -> AuthPrincipal | None:
    now = time.monotonic()
    with _TOKEN_CACHE_LOCK:
        cached = _TOKEN_CACHE.get(token)
        if not cached:
            return None

        expires_at, principal = cached
        if expires_at <= now:
            _TOKEN_CACHE.pop(token, None)
            return None
        return principal


def _cache_set(token: str, principal: AuthPrincipal) -> None:
    expires_at = time.monotonic() + _token_cache_ttl_seconds()
    with _TOKEN_CACHE_LOCK:
        _TOKEN_CACHE[token] = (expires_at, principal)


def extract_bearer_token(request: Request) -> str:
    auth_header = request.headers.get("authorization")
    if not auth_header:
        # OAuth connect endpoints may be opened in a new browser window where
        # custom Authorization headers are unavailable; accept query token there only.
        if request.url.path in {"/api/slack/connect", "/api/discord/connect"}:
            query_token = request.query_params.get("access_token", "").strip()
            if query_token:
                return query_token
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")

    scheme, _, token = auth_header.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid bearer token")

    return token.strip()


async def verify_bearer_token(token: str) -> AuthPrincipal:
    cached = _cache_get(token)
    if cached:
        return cached

    supabase_url = os.getenv("SUPABASE_URL", "").strip()
    supabase_key = os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()

    if not supabase_url or not supabase_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication provider is not configured",
        )

    user_url = f"{supabase_url.rstrip('/')}/auth/v1/user"

    try:
        async with httpx.AsyncClient(timeout=_supabase_timeout_seconds()) as client:
            response = await client.get(
                user_url,
                headers={
                    "apikey": supabase_key,
                    "authorization": f"Bearer {token}",
                },
            )
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication provider unavailable",
        ) from exc

    if response.status_code in {status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN}:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired auth token")

    if response.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication verification failed",
        )

    payload = response.json()
    if not isinstance(payload, dict):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid auth token")

    principal = _principal_from_supabase_user(payload, token)
    _cache_set(token, principal)
    return principal


async def authenticate_request(request: Request) -> AuthPrincipal:
    token = extract_bearer_token(request)
    return await verify_bearer_token(token)


def should_require_auth(request: Request) -> bool:
    """Return True if the request should pass through auth enforcement."""
    if not is_auth_enforced():
        return False

    # Let CORS preflight pass through middleware without bearer auth.
    if request.method.upper() == "OPTIONS":
        return False

    path = request.url.path

    # Public docs and health probes
    if path in {"/", "/health", "/openapi.json"}:
        return False
    if path.startswith("/docs") or path.startswith("/redoc"):
        return False

    # Enforce auth only for API routes
    if not path.startswith("/api"):
        return False

    for prefix in _PUBLIC_API_PREFIXES:
        if path == prefix or path.startswith(prefix + "/"):
            return False

    return True
