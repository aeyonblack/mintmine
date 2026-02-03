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
    defined in models.
    """
    # Import models to register them with Base
    from app.models.alert import Alert, AlertRun, NotificationDelivery

    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")
