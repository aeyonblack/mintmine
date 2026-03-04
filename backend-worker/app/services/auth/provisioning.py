"""Internal user provisioning from verified auth principals."""

from __future__ import annotations

from datetime import datetime
from typing import Any
import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.lib.auth import AuthPrincipal
from app.models.user import User, UserIdentity


def _sanitize_onboarding_data(value: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(value, dict):
        return {}
    return value


def _apply_principal_updates(user: User, principal: AuthPrincipal) -> None:
    changed = False

    if principal.email and user.email != principal.email:
        user.email = principal.email
        changed = True

    # Keep user-edited profile values stable; only hydrate provider defaults when blank.
    if principal.full_name and not user.full_name:
        user.full_name = principal.full_name
        changed = True

    if principal.preferred_name and not user.preferred_name:
        user.preferred_name = principal.preferred_name
        changed = True

    if principal.avatar_url and not user.avatar_url:
        user.avatar_url = principal.avatar_url
        changed = True

    if changed:
        user.updated_at = datetime.utcnow()


def _ensure_identity(db: Session, user: User, principal: AuthPrincipal) -> None:
    identity = (
        db.query(UserIdentity)
        .filter(
            UserIdentity.provider == principal.provider,
            UserIdentity.provider_user_id == principal.provider_user_id,
        )
        .first()
    )

    if identity is None:
        identity = UserIdentity(
            user_id=user.id,
            provider=principal.provider,
            provider_user_id=principal.provider_user_id,
            email_snapshot=principal.email,
        )
        db.add(identity)
        return

    if identity.user_id != user.id:
        # If provider subject was previously linked to a different user_id, keep canonical mapping.
        identity.user_id = user.id

    if principal.email and identity.email_snapshot != principal.email:
        identity.email_snapshot = principal.email


def _create_user_from_principal(principal: AuthPrincipal) -> User:
    return User(
        id=principal.user_id,
        email=principal.email,
        full_name=principal.full_name,
        preferred_name=principal.preferred_name,
        avatar_url=principal.avatar_url,
        account_status="active",
        onboarding_status="pending",
        onboarding_step=1,
        onboarding_data={},
    )


def provision_user_from_principal(db: Session, principal: AuthPrincipal) -> User:
    """
    Ensure app user + provider identity exist for this principal.

    Idempotent under retries and safe under basic concurrent insert races via
    unique constraints + retry fetch.
    """
    for _ in range(2):
        user = db.query(User).filter(User.id == principal.user_id).first()
        if user is None:
            user = _create_user_from_principal(principal)
            db.add(user)
        else:
            _apply_principal_updates(user, principal)

        _ensure_identity(db, user, principal)

        try:
            db.commit()
            db.refresh(user)
            return user
        except IntegrityError:
            db.rollback()
            # Retry once to resolve races on unique constraints.
            continue

    # Final read-after-retry.
    user = db.query(User).filter(User.id == principal.user_id).first()
    if user is None:
        raise RuntimeError("Failed to provision user")
    return user


def get_user_by_id(db: Session, user_id: uuid.UUID) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def update_onboarding_progress(
    db: Session,
    user: User,
    *,
    onboarding_step: int | None = None,
    full_name: str | None = None,
    onboarding_data: dict[str, Any] | None = None,
) -> User:
    updated = False

    if full_name is not None:
        trimmed = full_name.strip()
        if trimmed and user.full_name != trimmed:
            user.full_name = trimmed
            updated = True

    if onboarding_step is not None:
        safe_step = max(1, onboarding_step)
        if safe_step > (user.onboarding_step or 1):
            user.onboarding_step = safe_step
            updated = True

    if onboarding_data is not None:
        incoming = _sanitize_onboarding_data(onboarding_data)
        merged = dict(user.onboarding_data or {})
        merged.update(incoming)
        if merged != (user.onboarding_data or {}):
            user.onboarding_data = merged
            updated = True

    if user.onboarding_status != "completed" and user.onboarding_status != "pending":
        user.onboarding_status = "pending"
        updated = True

    if updated:
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)

    return user


def complete_onboarding(db: Session, user: User) -> User:
    user.onboarding_status = "completed"
    user.onboarding_step = max(user.onboarding_step or 1, 3)
    if user.onboarding_completed_at is None:
        user.onboarding_completed_at = datetime.utcnow()
    user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return user
