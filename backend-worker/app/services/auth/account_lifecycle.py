"""Account lifecycle operations (deletion and cleanup)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import os
import uuid

import httpx
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.discord import DiscordLink
from app.models.engagement import EngagementEvent
from app.models.inbox import InAppNotification
from app.models.slack import SlackLink
from app.models.telegram import TelegramLink
from app.models.user import User, UserIdentity, UserSession


@dataclass(frozen=True)
class AccountDeletionResult:
    mode: str
    auth_user_deleted: bool


def _supabase_admin_is_configured() -> bool:
    return bool(
        os.getenv("SUPABASE_URL", "").strip()
        and os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    )


async def _delete_supabase_auth_user(user_id: uuid.UUID) -> bool:
    """
    Delete auth user from Supabase when service-role credentials are configured.

    Returns:
        True when deletion was successful (or user already absent), else False.
    """
    if not _supabase_admin_is_configured():
        return False

    supabase_url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    service_role_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    endpoint = f"{supabase_url}/auth/v1/admin/users/{user_id}"

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.delete(
                endpoint,
                headers={
                    "apikey": service_role_key,
                    "authorization": f"Bearer {service_role_key}",
                },
            )
    except httpx.RequestError:
        return False

    # Supabase admin delete typically returns 200/204.
    # Treat 404 as success for idempotency.
    return response.status_code in {200, 204, 404}


def _purge_local_user_data(db: Session, user_id: uuid.UUID) -> None:
    """Delete user-scoped domain data from local database."""
    db.query(Alert).filter(Alert.user_id == user_id).delete(synchronize_session=False)
    db.query(InAppNotification).filter(InAppNotification.user_id == user_id).delete(
        synchronize_session=False
    )
    db.query(EngagementEvent).filter(EngagementEvent.user_id == user_id).delete(
        synchronize_session=False
    )
    db.query(TelegramLink).filter(TelegramLink.user_id == user_id).delete(synchronize_session=False)
    db.query(SlackLink).filter(SlackLink.user_id == user_id).delete(synchronize_session=False)
    db.query(DiscordLink).filter(DiscordLink.user_id == user_id).delete(synchronize_session=False)
    db.query(UserSession).filter(UserSession.user_id == user_id).delete(synchronize_session=False)


async def delete_user_account(db: Session, user_id: uuid.UUID) -> AccountDeletionResult:
    """
    Delete user account data.

    Behavior:
    - If Supabase admin delete is configured and succeeds, remove local user row.
    - Otherwise purge local data and disable/anonymize user to block future access.
    """
    auth_user_deleted = await _delete_supabase_auth_user(user_id)

    _purge_local_user_data(db, user_id)
    db.query(UserIdentity).filter(UserIdentity.user_id == user_id).delete(synchronize_session=False)

    user = db.query(User).filter(User.id == user_id).first()
    if auth_user_deleted:
        if user is not None:
            db.delete(user)
        mode = "hard_deleted"
    else:
        # Fallback mode when Supabase admin deletion is not configured/available.
        # We still remove local data and scrub profile PII.
        if user is not None:
            user.account_status = "disabled"
            user.email = None
            user.full_name = None
            user.preferred_name = None
            user.work_function = None
            user.avatar_id = None
            user.avatar_url = None
            user.onboarding_data = {}
            user.updated_at = datetime.utcnow()
        mode = "disabled_local_only"

    db.commit()
    return AccountDeletionResult(mode=mode, auth_user_deleted=auth_user_deleted)
