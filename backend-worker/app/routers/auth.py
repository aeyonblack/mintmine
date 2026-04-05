"""Auth router for user profile and onboarding state APIs."""

from __future__ import annotations

from datetime import datetime
import hmac
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field, field_serializer
from sqlalchemy.orm import Session

from app.database import get_db
from app.lib.auth import AuthPrincipal
from app.lib.user_context import resolve_user_context
from app.models.user import User
from app.services.auth.account_lifecycle import delete_user_account
from app.services.billing.state import get_user_billing_state
from app.services.auth.provisioning import (
    complete_onboarding,
    get_user_by_id,
    provision_user_from_principal,
    update_onboarding_progress,
)
from app.services.auth.sessions import list_active_user_sessions, touch_user_session

router = APIRouter(prefix="/api/auth", tags=["auth"])
DELETE_ACCOUNT_CONFIRMATION_TEXT = "DELETE"
MAX_FAVORITE_SUBREDDITS = 10
ALLOWED_AVATAR_IDS = {
    "aiden.svg",
    "alex.svg",
    "chase.svg",
    "christopher.svg",
    "eden.svg",
    "george.svg",
    "kathy.svg",
    "liam.svg",
    "mason.svg",
}


class AuthMeResponse(BaseModel):
    id: Any
    email: str | None = None
    full_name: str | None = None
    preferred_name: str | None = None
    work_function: str | None = None
    avatar_id: str | None = None
    avatar_url: str | None = None
    favorite_subreddits: list[str] = Field(default_factory=list)
    account_status: str
    onboarding_status: str
    onboarding_step: int
    onboarding_data: dict[str, Any] = Field(default_factory=dict)
    onboarding_completed_at: datetime | None = None
    plan_slug: str | None = None
    subscription_status: str
    billing_gate_required: bool
    created_at: datetime
    updated_at: datetime

    @field_serializer("id")
    def _serialize_id(self, value: Any) -> str:
        return str(value)


class OnboardingUpdateRequest(BaseModel):
    onboarding_step: int | None = Field(default=None, ge=1, le=20)
    full_name: str | None = Field(default=None, max_length=255)
    onboarding_data: dict[str, Any] | None = Field(default=None)


class OnboardingCompleteResponse(BaseModel):
    ok: bool
    user: AuthMeResponse


class OnboardingUpdateResponse(BaseModel):
    ok: bool
    user: AuthMeResponse


class DeleteAccountRequest(BaseModel):
    confirmation: str = Field(..., min_length=3, max_length=64)


class DeleteAccountResponse(BaseModel):
    ok: bool
    auth_user_deleted: bool
    mode: str


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, max_length=255)
    preferred_name: str | None = Field(default=None, max_length=120)
    work_function: str | None = Field(default=None, max_length=120)
    avatar_id: str | None = Field(default=None, max_length=64)
    favorite_subreddits: list[str] | None = None


class ProfileUpdateResponse(BaseModel):
    ok: bool
    user: AuthMeResponse


class AuthSessionResponse(BaseModel):
    id: Any
    label: str
    location: str
    current: bool
    created_at: datetime
    last_seen_at: datetime

    @field_serializer("id")
    def _serialize_id(self, value: Any) -> str:
        return str(value)


def _get_principal_from_request(request: Request) -> AuthPrincipal:
    principal = getattr(request.state, "auth_principal", None)
    if not isinstance(principal, AuthPrincipal):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return principal


def _user_to_response(db: Session, user: User) -> AuthMeResponse:
    billing_state = get_user_billing_state(db, user)
    return AuthMeResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        preferred_name=user.preferred_name,
        work_function=user.work_function,
        avatar_id=user.avatar_id,
        avatar_url=user.avatar_url,
        favorite_subreddits=_normalize_favorite_subreddits(user.favorite_subreddits),
        account_status=user.account_status,
        onboarding_status=user.onboarding_status,
        onboarding_step=user.onboarding_step or 1,
        onboarding_data=user.onboarding_data or {},
        onboarding_completed_at=user.onboarding_completed_at,
        plan_slug=billing_state.plan_slug.value if billing_state.plan_slug else None,
        subscription_status=billing_state.subscription_status.value,
        billing_gate_required=billing_state.billing_gate_required,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


def _get_user_or_404(db: Session, request: Request) -> User:
    user_ctx = resolve_user_context(request)
    user = get_user_by_id(db, user_ctx.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


def _get_or_provision_user(db: Session, request: Request) -> User:
    principal = _get_principal_from_request(request)
    user = get_user_by_id(db, principal.user_id)
    if user is not None:
        return user
    return provision_user_from_principal(db, principal)


def _clean_profile_value(value: str | None) -> str | None:
    if value is None:
        return None
    trimmed = value.strip()
    return trimmed if trimmed else None


def _normalize_subreddit_key(value: str) -> str:
    return value.strip().lower().removeprefix("r/").strip()


def _normalize_favorite_subreddits(values: list[str] | None) -> list[str]:
    if not isinstance(values, list) or not values:
        return []

    normalized: list[str] = []
    seen: set[str] = set()

    for value in values:
        key = _normalize_subreddit_key(value)
        if not key or key in seen:
            continue

        normalized.append(key)
        seen.add(key)

        if len(normalized) >= MAX_FAVORITE_SUBREDDITS:
            break

    return normalized


def _build_session_label(user_agent: str | None) -> str:
    if not user_agent:
        return "Unknown client"

    agent = user_agent.lower()
    if "edg/" in agent:
        browser = "Edge"
    elif "chrome/" in agent and "edg/" not in agent:
        browser = "Chrome"
    elif "firefox/" in agent:
        browser = "Firefox"
    elif "safari/" in agent and "chrome/" not in agent:
        browser = "Safari"
    else:
        browser = "Browser"

    if "iphone" in agent or "ipad" in agent or "android" in agent:
        device = "Mobile"
    elif "mac os x" in agent:
        device = "macOS"
    elif "windows nt" in agent:
        device = "Windows"
    elif "linux" in agent:
        device = "Linux"
    else:
        device = "Desktop"

    return f"{browser} on {device}"


def _build_session_location(ip_address: str | None) -> str:
    if not ip_address:
        return "Unknown location"
    return f"IP {ip_address}"


@router.get("/me", response_model=AuthMeResponse)
async def get_auth_me(request: Request, db: Session = Depends(get_db)):
    principal = _get_principal_from_request(request)
    user = provision_user_from_principal(db, principal)
    return _user_to_response(db, user)


@router.patch("/profile", response_model=ProfileUpdateResponse)
async def patch_profile(
    payload: ProfileUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    user = _get_or_provision_user(db, request)
    updated = False

    if payload.full_name is not None:
        next_full_name = _clean_profile_value(payload.full_name)
        if user.full_name != next_full_name:
            user.full_name = next_full_name
            updated = True

    if payload.preferred_name is not None:
        next_preferred = _clean_profile_value(payload.preferred_name)
        if user.preferred_name != next_preferred:
            user.preferred_name = next_preferred
            updated = True

    if payload.work_function is not None:
        next_work_function = _clean_profile_value(payload.work_function)
        if user.work_function != next_work_function:
            user.work_function = next_work_function
            updated = True

    if payload.avatar_id is not None:
        next_avatar_id = _clean_profile_value(payload.avatar_id)
        if next_avatar_id is not None and next_avatar_id not in ALLOWED_AVATAR_IDS:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid avatar selection")
        if user.avatar_id != next_avatar_id:
            user.avatar_id = next_avatar_id
            updated = True

    if payload.favorite_subreddits is not None:
        next_favorites = _normalize_favorite_subreddits(payload.favorite_subreddits)
        current_favorites = _normalize_favorite_subreddits(user.favorite_subreddits)
        if current_favorites != next_favorites:
            user.favorite_subreddits = next_favorites
            updated = True

    if updated:
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)

    return {"ok": True, "user": _user_to_response(db, user)}


@router.patch("/onboarding", response_model=OnboardingUpdateResponse)
async def patch_onboarding(
    payload: OnboardingUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    user = _get_user_or_404(db, request)
    user = update_onboarding_progress(
        db,
        user,
        onboarding_step=payload.onboarding_step,
        full_name=payload.full_name,
        onboarding_data=payload.onboarding_data,
    )
    return {"ok": True, "user": _user_to_response(db, user)}


@router.post("/onboarding/complete", response_model=OnboardingCompleteResponse)
async def post_onboarding_complete(request: Request, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, request)
    user = complete_onboarding(db, user)
    return {"ok": True, "user": _user_to_response(db, user)}


@router.post("/delete-account", response_model=DeleteAccountResponse)
async def post_delete_account(
    payload: DeleteAccountRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    principal = _get_principal_from_request(request)
    confirmation = payload.confirmation.strip().upper()
    if not hmac.compare_digest(confirmation, DELETE_ACCOUNT_CONFIRMATION_TEXT):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid deletion confirmation")

    result = await delete_user_account(db, principal.user_id)
    return {"ok": True, "auth_user_deleted": result.auth_user_deleted, "mode": result.mode}


@router.get("/sessions", response_model=list[AuthSessionResponse])
async def get_auth_sessions(request: Request, db: Session = Depends(get_db)):
    principal = _get_principal_from_request(request)
    provision_user_from_principal(db, principal)

    touch_user_session(db, principal, request)
    sessions = list_active_user_sessions(db, principal.user_id)
    current_session_key = (principal.session_id or principal.token_fingerprint).strip()

    return [
        AuthSessionResponse(
            id=session.id,
            label=_build_session_label(session.user_agent),
            location=_build_session_location(session.ip_address),
            current=session.session_key == current_session_key,
            created_at=session.created_at,
            last_seen_at=session.last_seen_at,
        )
        for session in sessions
    ]
