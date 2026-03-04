"""Session tracking for authenticated users."""

from __future__ import annotations

from datetime import datetime, timedelta
import os
import re
import uuid

from fastapi import Request
from sqlalchemy.orm import Session

from app.lib.auth import AuthPrincipal
from app.models.user import User, UserSession

_MAX_USER_AGENT_LENGTH = 512


def _session_touch_interval_seconds() -> int:
    raw = os.getenv("AUTH_SESSION_TOUCH_INTERVAL_SECONDS", "60").strip() or "60"
    try:
        parsed = int(raw)
    except ValueError:
        parsed = 60
    return max(5, parsed)


def _extract_request_ip(request: Request) -> str | None:
    forwarded_for = request.headers.get("x-forwarded-for", "").strip()
    if forwarded_for:
        first = forwarded_for.split(",")[0].strip()
        if first:
            return first[:64]

    real_ip = request.headers.get("x-real-ip", "").strip()
    if real_ip:
        return real_ip[:64]

    client = request.client
    if client and client.host:
        return str(client.host)[:64]
    return None


def _normalize_user_agent(user_agent: str | None) -> str | None:
    if not user_agent:
        return None
    condensed = re.sub(r"\s+", " ", user_agent).strip()
    if not condensed:
        return None
    return condensed[:_MAX_USER_AGENT_LENGTH]


def touch_user_session(db: Session, principal: AuthPrincipal, request: Request) -> None:
    """Create/update the user's active auth session from the current request."""
    user_exists = db.query(User.id).filter(User.id == principal.user_id).first()
    if user_exists is None:
        # Session rows are tied to internal users; provisioning happens on /api/auth/me.
        return

    session_key = (principal.session_id or principal.token_fingerprint).strip()
    if not session_key:
        return

    now = datetime.utcnow()
    touch_threshold = now - timedelta(seconds=_session_touch_interval_seconds())
    user_agent = _normalize_user_agent(request.headers.get("user-agent"))
    ip_address = _extract_request_ip(request)

    existing = (
        db.query(UserSession)
        .filter(UserSession.user_id == principal.user_id, UserSession.session_key == session_key)
        .first()
    )

    if existing is None:
        db.add(
            UserSession(
                user_id=principal.user_id,
                session_key=session_key,
                session_id=principal.session_id,
                provider=principal.provider,
                user_agent=user_agent,
                ip_address=ip_address,
                created_at=now,
                last_seen_at=now,
            )
        )
        db.commit()
        return

    should_commit = False
    if existing.last_seen_at is None or existing.last_seen_at <= touch_threshold:
        existing.last_seen_at = now
        should_commit = True

    if existing.user_agent != user_agent:
        existing.user_agent = user_agent
        should_commit = True

    if existing.ip_address != ip_address:
        existing.ip_address = ip_address
        should_commit = True

    if existing.session_id != principal.session_id:
        existing.session_id = principal.session_id
        should_commit = True

    if existing.revoked_at is not None:
        existing.revoked_at = None
        should_commit = True

    if should_commit:
        db.commit()


def list_active_user_sessions(
    db: Session,
    user_id: uuid.UUID,
) -> list[UserSession]:
    return (
        db.query(UserSession)
        .filter(UserSession.user_id == user_id, UserSession.revoked_at.is_(None))
        .order_by(UserSession.last_seen_at.desc(), UserSession.created_at.desc())
        .limit(20)
        .all()
    )

