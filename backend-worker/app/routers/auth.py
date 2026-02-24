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
from app.services.auth.provisioning import (
    complete_onboarding,
    get_user_by_id,
    provision_user_from_principal,
    update_onboarding_progress,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])
DELETE_ACCOUNT_CONFIRMATION_TEXT = "DELETE"


class AuthMeResponse(BaseModel):
    id: Any
    email: str | None = None
    full_name: str | None = None
    avatar_url: str | None = None
    account_status: str
    onboarding_status: str
    onboarding_step: int
    onboarding_data: dict[str, Any] = Field(default_factory=dict)
    onboarding_completed_at: datetime | None = None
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


def _get_principal_from_request(request: Request) -> AuthPrincipal:
    principal = getattr(request.state, "auth_principal", None)
    if not isinstance(principal, AuthPrincipal):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return principal


def _user_to_response(user: User) -> AuthMeResponse:
    return AuthMeResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        avatar_url=user.avatar_url,
        account_status=user.account_status,
        onboarding_status=user.onboarding_status,
        onboarding_step=user.onboarding_step or 1,
        onboarding_data=user.onboarding_data or {},
        onboarding_completed_at=user.onboarding_completed_at,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


def _get_user_or_404(db: Session, request: Request) -> User:
    user_ctx = resolve_user_context(request)
    user = get_user_by_id(db, user_ctx.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get("/me", response_model=AuthMeResponse)
async def get_auth_me(request: Request, db: Session = Depends(get_db)):
    principal = _get_principal_from_request(request)
    user = provision_user_from_principal(db, principal)
    return _user_to_response(user)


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
    return {"ok": True, "user": _user_to_response(user)}


@router.post("/onboarding/complete", response_model=OnboardingCompleteResponse)
async def post_onboarding_complete(request: Request, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, request)
    user = complete_onboarding(db, user)
    return {"ok": True, "user": _user_to_response(user)}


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
