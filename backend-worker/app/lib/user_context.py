"""Authentication seam for resolving request user context."""

from __future__ import annotations

from dataclasses import dataclass
import uuid

from fastapi import HTTPException, Request, status


@dataclass(frozen=True)
class UserContext:
    user_id: uuid.UUID
    source: str
    email: str | None = None
    full_name: str | None = None
    preferred_name: str | None = None
    avatar_url: str | None = None
    provider: str | None = None
    provider_user_id: str | None = None


def resolve_user_context(request: Request | None = None) -> UserContext:
    """Return authenticated request user context or raise 401."""
    if request is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    user_ctx = getattr(request.state, "user_ctx", None)
    if isinstance(user_ctx, UserContext):
        return user_ctx

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required",
    )
