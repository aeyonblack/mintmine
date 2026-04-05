"""User and identity models for authenticated app users."""

from datetime import datetime
import uuid

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    # Supabase user id (sub) is the canonical app user id
    id = Column(UUID(as_uuid=True), primary_key=True)

    email = Column(String(320), nullable=True, index=True)
    full_name = Column(String(255), nullable=True)
    preferred_name = Column(String(120), nullable=True)
    work_function = Column(String(120), nullable=True)
    avatar_id = Column(String(64), nullable=True)
    avatar_url = Column(String(1024), nullable=True)
    favorite_subreddits = Column(JSONB, nullable=False, default=list)

    # active | disabled
    account_status = Column(String(20), nullable=False, default="active", index=True)

    # pending | completed
    onboarding_status = Column(String(20), nullable=False, default="pending", index=True)
    onboarding_step = Column(Integer, nullable=False, default=1)
    onboarding_data = Column(JSONB, nullable=False, default=dict)
    onboarding_completed_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    identities = relationship("UserIdentity", back_populates="user", cascade="all, delete-orphan")
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_users_status_onboarding", "account_status", "onboarding_status"),
    )

    def __repr__(self) -> str:
        return (
            f"<User id={self.id} email={self.email} status={self.account_status} "
            f"onboarding={self.onboarding_status}>"
        )


class UserIdentity(Base):
    __tablename__ = "user_identities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # MVP provider set to google, but schema supports future providers.
    provider = Column(String(50), nullable=False)
    provider_user_id = Column(String(255), nullable=False)
    email_snapshot = Column(String(320), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    user = relationship("User", back_populates="identities")

    __table_args__ = (
        UniqueConstraint("provider", "provider_user_id", name="uq_user_identities_provider_subject"),
        UniqueConstraint("user_id", "provider", name="uq_user_identities_user_provider"),
        Index("idx_user_identities_user", "user_id"),
    )

    def __repr__(self) -> str:
        return (
            f"<UserIdentity user={self.user_id} provider={self.provider} "
            f"subject={self.provider_user_id}>"
        )


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # session_key is canonical: prefers Supabase session_id, falls back to token fingerprint.
    session_key = Column(String(128), nullable=False)
    session_id = Column(String(255), nullable=True)
    provider = Column(String(50), nullable=False, default="google")
    user_agent = Column(String(512), nullable=True)
    ip_address = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    last_seen_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, index=True)
    revoked_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="sessions")

    __table_args__ = (
        UniqueConstraint("user_id", "session_key", name="uq_user_sessions_user_key"),
        Index("idx_user_sessions_user_last_seen", "user_id", "last_seen_at"),
    )

    def __repr__(self) -> str:
        return (
            f"<UserSession user={self.user_id} key={self.session_key[:12]} "
            f"last_seen={self.last_seen_at}>"
        )
