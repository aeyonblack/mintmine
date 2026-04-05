"""
Database configuration and session management.

Uses SQLAlchemy with PostgreSQL.
Connection pooling configured for production use.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL from environment variable
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/mintmine"
)

# Create engine with connection pooling
# pool_pre_ping: Test connections before using (handles stale connections)
# pool_size: Number of connections to maintain
# max_overflow: Additional connections when pool is full
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    echo=False,  # Set to True for SQL query logging
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()


def get_db():
    """
    Dependency for FastAPI endpoints.

    Usage:
        @app.get("/alerts")
        def get_alerts(db: Session = Depends(get_db)):
            return db.query(Alert).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database tables.

    Call this on application startup to create all tables
    defined in models.  Also runs any one-off column migrations
    that can't be expressed via create_all (which only creates
    missing tables, never alters existing ones).
    """
    # Import models to register them with Base
    from app.models.alert import Alert, AlertRun, NotificationDelivery
    from app.models.telegram import TelegramLink
    from app.models.slack import SlackLink
    from app.models.discord import DiscordLink
    from app.models.inbox import InAppNotification
    from app.models.engagement import EngagementEvent
    from app.models.user import User, UserIdentity, UserSession
    from app.models.billing import (
        BillingCustomer,
        BillingEvent,
        BillingInvoice,
        BillingSubscription,
        FeatureOverride,
        UsageCounter,
        UsageEvent,
    )

    Base.metadata.create_all(bind=engine)
    _migrate_alert_runs_results()
    _migrate_alerts_discord_enabled()
    _migrate_alerts_once_off_fields()
    _migrate_users_onboarding_fields()
    _migrate_users_profile_fields()
    _reconcile_billing_subscription_periods()
    print("✅ Database tables created successfully!")


def _migrate_alert_runs_results():
    """Add alert_runs.results JSONB column if it doesn't exist yet."""
    from sqlalchemy import text

    with engine.connect() as conn:
        row = conn.execute(text(
            "SELECT 1 FROM information_schema.columns "
            "WHERE table_name = 'alert_runs' AND column_name = 'results'"
        )).first()
        if row is None:
            conn.execute(text("ALTER TABLE alert_runs ADD COLUMN results JSONB"))
            conn.commit()
            print("✅ Migrated: added alert_runs.results column")


def _migrate_alerts_discord_enabled():
    """Add alerts.discord_enabled boolean column if it doesn't exist yet."""
    from sqlalchemy import text

    with engine.connect() as conn:
        row = conn.execute(text(
            "SELECT 1 FROM information_schema.columns "
            "WHERE table_name = 'alerts' AND column_name = 'discord_enabled'"
        )).first()
        if row is None:
            conn.execute(
                text(
                    "ALTER TABLE alerts "
                    "ADD COLUMN discord_enabled BOOLEAN NOT NULL DEFAULT FALSE"
                )
            )
            conn.commit()
            print("✅ Migrated: added alerts.discord_enabled column")


def _migrate_alerts_once_off_fields():
    """Add once-off alert columns if they don't exist yet."""
    from sqlalchemy import text

    with engine.connect() as conn:
        is_once_off_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'alerts' AND column_name = 'is_once_off'"
            )
        ).first()
        if is_once_off_row is None:
            conn.execute(
                text(
                    "ALTER TABLE alerts "
                    "ADD COLUMN is_once_off BOOLEAN NOT NULL DEFAULT FALSE"
                )
            )
            conn.commit()
            print("✅ Migrated: added alerts.is_once_off column")

        trigger_channel_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'alerts' AND column_name = 'trigger_channel'"
            )
        ).first()
        if trigger_channel_row is None:
            conn.execute(
                text(
                    "ALTER TABLE alerts "
                    "ADD COLUMN trigger_channel VARCHAR(20)"
                )
            )
            conn.commit()
            print("✅ Migrated: added alerts.trigger_channel column")


def _migrate_users_onboarding_fields():
    """Add users onboarding columns if users table exists from older schema."""
    from sqlalchemy import text

    with engine.connect() as conn:
        users_table_exists = conn.execute(
            text(
                "SELECT 1 FROM information_schema.tables "
                "WHERE table_name = 'users'"
            )
        ).first()
        if users_table_exists is None:
            return

        onboarding_status_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'users' AND column_name = 'onboarding_status'"
            )
        ).first()
        if onboarding_status_row is None:
            conn.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN onboarding_status VARCHAR(20) NOT NULL DEFAULT 'pending'"
                )
            )
            conn.commit()
            print("✅ Migrated: added users.onboarding_status column")

        onboarding_step_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'users' AND column_name = 'onboarding_step'"
            )
        ).first()
        if onboarding_step_row is None:
            conn.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN onboarding_step INTEGER NOT NULL DEFAULT 1"
                )
            )
            conn.commit()
            print("✅ Migrated: added users.onboarding_step column")

        onboarding_data_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'users' AND column_name = 'onboarding_data'"
            )
        ).first()
        if onboarding_data_row is None:
            conn.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN onboarding_data JSONB NOT NULL DEFAULT '{}'::jsonb"
                )
            )
            conn.commit()
            print("✅ Migrated: added users.onboarding_data column")

        onboarding_completed_at_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'users' AND column_name = 'onboarding_completed_at'"
            )
        ).first()
        if onboarding_completed_at_row is None:
            conn.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN onboarding_completed_at TIMESTAMP WITH TIME ZONE"
                )
            )
            conn.commit()
            print("✅ Migrated: added users.onboarding_completed_at column")

        account_status_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'users' AND column_name = 'account_status'"
            )
        ).first()
        if account_status_row is None:
            conn.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN account_status VARCHAR(20) NOT NULL DEFAULT 'active'"
                )
            )
            conn.commit()
            print("✅ Migrated: added users.account_status column")


def _reconcile_billing_subscription_periods():
    """Advance stale active subscription periods from paid invoices once on startup."""
    from app.services.billing.sync import reconcile_stale_subscription_periods

    db = SessionLocal()
    try:
        updated = reconcile_stale_subscription_periods(db)
        if updated:
            db.commit()
            print(f"✅ Reconciled: advanced {updated} stale billing period(s)")
        else:
            db.rollback()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def _migrate_users_profile_fields():
    """Add user profile columns introduced after initial auth rollout."""
    from sqlalchemy import text

    with engine.connect() as conn:
        users_table_exists = conn.execute(
            text(
                "SELECT 1 FROM information_schema.tables "
                "WHERE table_name = 'users'"
            )
        ).first()
        if users_table_exists is None:
            return

        preferred_name_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'users' AND column_name = 'preferred_name'"
            )
        ).first()
        if preferred_name_row is None:
            conn.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN preferred_name VARCHAR(120)"
                )
            )
            conn.commit()
            print("✅ Migrated: added users.preferred_name column")

        work_function_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'users' AND column_name = 'work_function'"
            )
        ).first()
        if work_function_row is None:
            conn.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN work_function VARCHAR(120)"
                )
            )
            conn.commit()
            print("✅ Migrated: added users.work_function column")

        avatar_id_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'users' AND column_name = 'avatar_id'"
            )
        ).first()
        if avatar_id_row is None:
            conn.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN avatar_id VARCHAR(64)"
                )
            )
            conn.commit()
            print("✅ Migrated: added users.avatar_id column")

        favorite_subreddits_row = conn.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = 'users' AND column_name = 'favorite_subreddits'"
            )
        ).first()
        if favorite_subreddits_row is None:
            conn.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN favorite_subreddits JSONB NOT NULL DEFAULT '[]'::jsonb"
                )
            )
            conn.commit()
            print("✅ Migrated: added users.favorite_subreddits column")
