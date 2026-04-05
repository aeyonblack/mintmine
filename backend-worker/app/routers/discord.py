"""
Discord Router

Provides:
- OAuth install/connect entrypoints for Discord app installation
- Internal link/unlink endpoints for mintbot-discord to bind a channel
"""

from fastapi import APIRouter, HTTPException, Query, Header, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
import os
import hmac
from urllib.parse import quote

from app.database import SessionLocal
from app.lib.user_context import resolve_user_context
from app.services.discord.links import upsert_link, deactivate_link, get_active_link_by_user_id
from app.services.inbox.service import create_notification
from app.lib.public_url import build_public_url

router = APIRouter(prefix="/api/discord", tags=["discord"])


def _get_db() -> Session:
    return SessionLocal()


def _get_shared_secret() -> str:
    secret = os.getenv("MINTBOT_DISCORD_SHARED_SECRET")
    if not secret:
        raise HTTPException(status_code=500, detail="MINTBOT_DISCORD_SHARED_SECRET not configured")
    return secret


def _verify_internal_secret(secret_header: str | None) -> None:
    expected = _get_shared_secret()
    if not secret_header or not hmac.compare_digest(secret_header, expected):
        raise HTTPException(status_code=401, detail="Invalid integration secret")


def _get_redirect_uri() -> str:
    redirect_path = os.getenv("DISCORD_REDIRECT_PATH", "/api/discord/oauth/callback")
    redirect_uri = build_public_url(
        path=redirect_path,
        explicit_url=os.getenv("DISCORD_REDIRECT_URL"),  # legacy override
    )
    if redirect_uri:
        return redirect_uri

    raise HTTPException(
        status_code=500,
        detail="Public base URL not configured (set NGROK_BASE or BASE_URL)",
    )


@router.get("/connect")
async def discord_connect():
    client_id = os.getenv("DISCORD_CLIENT_ID") or os.getenv("DISCORD_APPLICATION_ID")
    if not client_id:
        raise HTTPException(
            status_code=500, detail="DISCORD_CLIENT_ID or DISCORD_APPLICATION_ID not configured"
        )

    permissions = os.getenv("DISCORD_BOT_PERMISSIONS", "3072")
    redirect_uri = quote(_get_redirect_uri(), safe="")

    url = (
        "https://discord.com/oauth2/authorize"
        f"?client_id={client_id}"
        "&scope=bot%20applications.commands"
        "&response_type=code"
        f"&permissions={permissions}"
        f"&redirect_uri={redirect_uri}"
    )
    return RedirectResponse(url=url)


@router.get("/oauth/callback")
async def discord_oauth_callback(
    code: str | None = Query(default=None),
    error: str | None = Query(default=None),
):
    if error:
        return HTMLResponse(
            content=f"<h3>Discord connection failed</h3><p>{error}</p>",
            status_code=400,
        )

    if not code:
        raise HTTPException(status_code=400, detail="Missing code")

    app_url = os.getenv("APP_URL", "https://mintmine.dev")
    return HTMLResponse(
        content=(
            "<h3>Discord app installed</h3>"
            "<p>Next step: in your target Discord channel, run "
            "<code>/mintbot settings action:connect</code> to finish linking.</p>"
            f"<p><a href=\"{app_url}\">Open Mintmine</a></p>"
        )
    )


class DiscordLinkRequest(BaseModel):
    guild_id: str = Field(..., min_length=1, max_length=64)
    channel_id: str = Field(..., min_length=1, max_length=64)
    guild_name: str | None = Field(default=None, max_length=255)
    channel_name: str | None = Field(default=None, max_length=255)
    discord_user_id: str | None = Field(default=None, max_length=64)
    discord_username: str | None = Field(default=None, max_length=255)


@router.post("/link")
async def link_discord_channel(
    payload: DiscordLinkRequest,
    request: Request,
    x_mintbot_secret: str | None = Header(default=None),
):
    _verify_internal_secret(x_mintbot_secret)
    user_ctx = resolve_user_context(request)

    db = _get_db()
    try:
        link = upsert_link(
            db,
            user_id=user_ctx.user_id,
            guild_id=payload.guild_id,
            channel_id=payload.channel_id,
            guild_name=payload.guild_name,
            channel_name=payload.channel_name,
            discord_user_id=payload.discord_user_id,
            discord_username=payload.discord_username,
        )
        create_notification(
            db,
            user_id=user_ctx.user_id,
            notification_type="channel_linked",
            title="Discord channel linked",
            message=(
                f"Connected Discord channel "
                f"{link.channel_name or link.channel_id} in {link.guild_name or link.guild_id}."
            ),
            metadata={
                "channel": "discord",
                "guild_id": link.guild_id,
                "guild_name": link.guild_name,
                "channel_id": link.channel_id,
                "channel_name": link.channel_name,
            },
            action_url="/home/alerts",
            action_label="View alerts",
            dedupe_key=f"channel_linked:discord:{link.guild_id}:{link.channel_id}",
            dedupe_window_seconds=300,
        )
        response_payload = {
            "ok": True,
            "linked": True,
            "guild_id": link.guild_id,
            "guild_name": link.guild_name,
            "channel_id": link.channel_id,
            "channel_name": link.channel_name,
        }
    finally:
        db.close()

    return response_payload


@router.post("/unlink")
async def unlink_discord_channel(
    request: Request,
    x_mintbot_secret: str | None = Header(default=None),
):
    _verify_internal_secret(x_mintbot_secret)
    user_ctx = resolve_user_context(request)

    db = _get_db()
    try:
        existing_link = get_active_link_by_user_id(db, user_ctx.user_id)
        removed = deactivate_link(db, user_ctx.user_id)
        if removed:
            create_notification(
                db,
                user_id=user_ctx.user_id,
                notification_type="channel_unlinked",
                title="Discord channel unlinked",
                message=(
                    "Discord notifications have been disconnected."
                    if not existing_link
                    else f"Disconnected Discord channel "
                    f"{existing_link.channel_name or existing_link.channel_id}."
                ),
                metadata={
                    "channel": "discord",
                    "guild_id": existing_link.guild_id if existing_link else None,
                    "guild_name": existing_link.guild_name if existing_link else None,
                    "channel_id": existing_link.channel_id if existing_link else None,
                    "channel_name": existing_link.channel_name if existing_link else None,
                },
                action_url="/home/alerts",
                action_label="View alerts",
                dedupe_key=f"channel_unlinked:discord:{user_ctx.user_id}",
                dedupe_window_seconds=120,
            )
    finally:
        db.close()

    return {
        "ok": True,
        "linked": False,
        "removed": removed,
    }
