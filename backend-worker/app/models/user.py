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
    avatar_url = Column(String(1024), nullable=True)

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
