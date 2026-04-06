"""
MintMine Backend Worker - Content Mining Service
Mine conversations and reviews from Reddit, Shopify, and more.
"""

from pathlib import Path
from dotenv import load_dotenv

# Load .env from backend-worker root regardless of cwd
load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")

from fastapi import FastAPI
from fastapi import HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import SessionLocal
from app.lib.auth import authenticate_request, should_require_auth
from app.lib.env_guard import validate_runtime_env
from app.lib.user_context import UserContext
from app.models.user import User
from app.services.auth.sessions import touch_user_session
from app.services.billing.entitlements import should_enforce_billing_gate
from app.services.billing.errors import BillingError, billing_error_response
from app.services.billing.state import get_user_billing_state
from app.routers import (
    auth,
    shopify,
    reddit,
    google_play,
    apple_app_store,
    hackernews,
    producthunt,
    chrome_web_store,
    search,
    apps,
    reviews,
    analytics,
    threads,
    alerts,
    health,
    telegram,
    notifications,
    slack,
    discord,
    inbox,
    engagement,
    billing,
)

# Create FastAPI app
app = FastAPI(
    title="MintMine Content Miner",
    description="Mine conversations and reviews from Reddit, Google Play, Apple App Store, Chrome Web Store, Hacker News, Product Hunt, and more",
    version="0.8.0"
)

# CORS middleware (allow frontend to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000",
        "https://getmintmine.app",
        "https://www.getmintmine.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(BillingError)
async def billing_error_handler(_request: Request, exc: BillingError):
    return billing_error_response(exc)


def _is_disabled_user(user_id) -> bool:
    db = SessionLocal()
    try:
        status_row = db.query(User.account_status).filter(User.id == user_id).first()
        if not status_row:
            return False
        account_status = status_row[0]
        return account_status == "disabled"
    finally:
        db.close()


def _record_session_activity(request: Request, principal) -> None:
    db = SessionLocal()
    try:
        touch_user_session(db, principal, request)
    finally:
        db.close()


def _is_billing_gated_user(user_id) -> bool:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            return False
        return get_user_billing_state(db, user).billing_gate_required
    finally:
        db.close()


@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    """
    Enforce bearer auth on protected /api routes.

    Public health/docs and specific webhook/OAuth callback endpoints remain open.
    """
    if not should_require_auth(request):
        return await call_next(request)

    try:
        principal = await authenticate_request(request)
    except HTTPException as exc:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    if request.url.path != "/api/auth/me" and _is_disabled_user(principal.user_id):
        return JSONResponse(status_code=403, content={"detail": "Account disabled"})

    request.state.auth_principal = principal
    request.state.user_ctx = UserContext(
        user_id=principal.user_id,
        source="supabase_jwt",
        email=principal.email,
        full_name=principal.full_name,
        preferred_name=principal.preferred_name,
        avatar_url=principal.avatar_url,
        provider=principal.provider,
        provider_user_id=principal.provider_user_id,
    )

    try:
        _record_session_activity(request, principal)
    except Exception:
        # Session telemetry should never block API requests.
        pass

    if should_enforce_billing_gate(request.url.path) and _is_billing_gated_user(principal.user_id):
        return billing_error_response(
            BillingError(
                "BILLING_REQUIRED",
                "An active subscription is required to access this feature.",
                status_code=402,
                details={
                    "required_plan": "builder",
                    "upgrade_path": "/settings/billing",
                },
            )
        )

    return await call_next(request)

# Include routers
app.include_router(auth.router)  # Auth/profile/onboarding
app.include_router(billing.router)  # Billing + Lemon Squeezy webhooks
app.include_router(search.router)  # Unified search endpoint
app.include_router(reviews.router)  # Paginated review fetching for review mining
app.include_router(analytics.router)  # Analytics endpoints (keywords, features, etc.)
app.include_router(alerts.router)  # Smart Alerts CRUD endpoints
app.include_router(telegram.router)  # Telegram webhook
app.include_router(notifications.router)  # Channel connection status
app.include_router(slack.router)  # Slack OAuth connect
app.include_router(discord.router)  # Discord connect + channel link
app.include_router(inbox.router)  # In-app inbox notifications
app.include_router(engagement.router)  # Product engagement analytics/events
app.include_router(health.router)  # Health check and monitoring
app.include_router(shopify.router)
app.include_router(reddit.router)
app.include_router(google_play.router)
app.include_router(apple_app_store.router)
app.include_router(chrome_web_store.router)
app.include_router(hackernews.router)
app.include_router(producthunt.router)
app.include_router(apps.router)  # App lookup for Search -> Select -> Scrape
app.include_router(threads.router)  # Thread detail for deep-dive view



@app.on_event("startup")
async def startup():
    """Create database tables on first boot (idempotent)."""
    validate_runtime_env(process_name="api")
    from app.database import init_db
    init_db()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "MintMine Content Miner",
        "version": "0.8.0",
        "status": "running",
        "endpoints": {
            "search": "/api/search",
            "alerts": "/api/alerts",
            "inbox": "/api/inbox",
            "engagement": "/api/engagement/*",
            "billing": "/api/billing/*",
            "usage": "/api/usage",
            "discord": "/api/discord/*",
            "health": "/api/health",
            "analytics": "/api/analytics/*",
            "threads": "/api/threads/*",
            "reddit": "/api/reddit/*",
            "hackernews": "/api/hackernews/*",
            "producthunt": "/api/producthunt/*",
            "google_play": "/api/google-play/*",
            "apple_app_store": "/api/apple-app-store/*",
            "chrome_web_store": "/api/chrome-web-store/*",
            "shopify": "/api/shopify/*",
            "apps": "/api/apps/*",
            "reviews": "/api/reviews/*"
        },
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
