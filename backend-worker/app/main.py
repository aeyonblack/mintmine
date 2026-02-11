"""
MintMine Backend Worker - Content Mining Service
Mine conversations and reviews from Reddit, Shopify, and more.
"""

from pathlib import Path
from dotenv import load_dotenv

# Load .env from backend-worker root regardless of cwd
load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.lib.env_guard import validate_runtime_env
from app.routers import (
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
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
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
