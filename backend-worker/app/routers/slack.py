"""
Slack OAuth Router

Connects a Slack workspace and stores bot/webhook credentials.
"""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy.orm import Session
from datetime import datetime
import os
import hmac
import hashlib
import base64
import uuid
import httpx

from app.database import SessionLocal
from app.lib.user_context import resolve_user_context
from app.services.slack.links import upsert_link
from app.services.inbox.service import create_notification
from app.lib.public_url import build_public_url

router = APIRouter(prefix="/api/slack", tags=["slack"])


def _get_db() -> Session:
    return SessionLocal()


def _get_redirect_uri() -> str:
    redirect_path = os.getenv("SLACK_REDIRECT_PATH", "/api/slack/oauth/callback")
    redirect_uri = build_public_url(
        path=redirect_path,
        explicit_url=(os.getenv("SLACK_REDIRECT_URL") or os.getenv("SLACK_REDIRECT_URI")),  # legacy
    )
    if redirect_uri:
        return redirect_uri

    raise HTTPException(
        status_code=500,
        detail="Public base URL not configured (set NGROK_BASE or BASE_URL)",
    )


def _build_state(user_id: str) -> str:
    secret = os.getenv("SLACK_OAUTH_STATE_SECRET")
    ts = str(int(datetime.utcnow().timestamp()))
    msg = f"{user_id}:{ts}"
    if secret:
        sig = hmac.new(secret.encode(), msg.encode(), hashlib.sha256).hexdigest()
    else:
        # Development fallback when signature secret is not configured.
        sig = "nosig"
    payload = f"{msg}:{sig}".encode()
    return base64.urlsafe_b64encode(payload).decode()


def _resolve_user_id_from_state(state: str) -> uuid.UUID | None:
    secret = os.getenv("SLACK_OAUTH_STATE_SECRET")
    try:
        decoded = base64.urlsafe_b64decode(state.encode()).decode()
        parts = decoded.split(":")
        if len(parts) != 3:
            return None
        state_user, ts, sig = parts
        if secret:
            msg = f"{state_user}:{ts}"
            expected = hmac.new(secret.encode(), msg.encode(), hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig, expected):
                return None
        elif sig != "nosig":
            return None

        return uuid.UUID(state_user)
    except Exception:
        return None


@router.get("/connect")
async def slack_connect(request: Request):
    user_ctx = resolve_user_context(request)
    client_id = os.getenv("SLACK_CLIENT_ID")
    if not client_id:
        raise HTTPException(status_code=500, detail="SLACK_CLIENT_ID not configured")

    redirect_uri = _get_redirect_uri()
    scopes = os.getenv("SLACK_BOT_SCOPES", "chat:write,incoming-webhook")
    state = _build_state(str(user_ctx.user_id))

    url = (
        "https://slack.com/oauth/v2/authorize"
        f"?client_id={client_id}"
        f"&scope={scopes}"
        f"&redirect_uri={redirect_uri}"
        f"&state={state}"
    )
    return RedirectResponse(url=url)


@router.get("/oauth/callback")
async def slack_oauth_callback(
    request: Request,
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
):
    if error:
        return HTMLResponse(
            content=f"<h3>Slack connection failed</h3><p>{error}</p>",
            status_code=400,
        )

    if not code:
        raise HTTPException(status_code=400, detail="Missing code")

    if not state:
        raise HTTPException(status_code=400, detail="Missing OAuth state")

    state_user_id = _resolve_user_id_from_state(state)
    if state_user_id is None:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")

    client_id = os.getenv("SLACK_CLIENT_ID")
    client_secret = os.getenv("SLACK_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise HTTPException(status_code=500, detail="Slack client credentials not set")

    redirect_uri = _get_redirect_uri()

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(
            "https://slack.com/api/oauth.v2.access",
            data={
                "client_id": client_id,
                "client_secret": client_secret,
                "code": code,
                "redirect_uri": redirect_uri,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        resp.raise_for_status()
        data = resp.json()

    if not data.get("ok"):
        return HTMLResponse(
            content=f"<h3>Slack connection failed</h3><p>{data.get('error')}</p>",
            status_code=400,
        )

    team = data.get("team") or {}
    incoming = data.get("incoming_webhook") or {}
    bot_token = data.get("access_token")

    db = _get_db()
    try:
        link = upsert_link(
            db,
            user_id=state_user_id,
            team_id=team.get("id"),
            team_name=team.get("name"),
            bot_token=bot_token,
            webhook_url=incoming.get("url"),
            webhook_channel=incoming.get("channel"),
            webhook_channel_id=incoming.get("channel_id"),
            webhook_configuration_url=incoming.get("configuration_url"),
        )
        create_notification(
            db,
            user_id=state_user_id,
            notification_type="channel_linked",
            title="Slack workspace linked",
            message=(
                f"Connected Slack workspace {link.team_name or link.team_id or 'workspace'}"
                + (
                    f" channel {link.webhook_channel or link.webhook_channel_id}."
                    if (link.webhook_channel or link.webhook_channel_id)
                    else "."
                )
            ),
            metadata={
                "channel": "slack",
                "team_id": link.team_id,
                "team_name": link.team_name,
                "webhook_channel": link.webhook_channel,
                "webhook_channel_id": link.webhook_channel_id,
            },
            action_url="/home/alerts",
            action_label="View alerts",
            dedupe_key=(
                f"channel_linked:slack:{link.team_id or 'none'}:"
                f"{link.webhook_channel_id or 'none'}"
            ),
            dedupe_window_seconds=300,
        )
    finally:
        db.close()

    app_url = os.getenv("APP_URL", "https://mintmine.dev")
    return HTMLResponse(
        content=(
            "<h3>Slack connected</h3>"
            "<p>You can return to Mintmine and enable Slack alerts.</p>"
            f"<p><a href=\"{app_url}\">Open Mintmine</a></p>"
        )
    )
