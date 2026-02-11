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

    Base.metadata.create_all(bind=engine)
    _migrate_alert_runs_results()
    _migrate_alerts_discord_enabled()
    _migrate_alerts_once_off_fields()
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
