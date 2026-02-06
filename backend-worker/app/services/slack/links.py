"""
Helpers for managing Slack links.
"""

from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.slack import SlackLink


def get_active_link_by_user_id(db: Session, user_id) -> Optional[SlackLink]:
    return (
        db.query(SlackLink)
        .filter(SlackLink.user_id == user_id, SlackLink.is_active == True)
        .first()
    )


def upsert_link(
    db: Session,
    user_id,
    team_id: Optional[str],
    team_name: Optional[str],
    bot_token: Optional[str],
    webhook_url: Optional[str],
    webhook_channel: Optional[str],
    webhook_channel_id: Optional[str],
    webhook_configuration_url: Optional[str],
) -> SlackLink:
    link = db.query(SlackLink).filter(SlackLink.user_id == user_id).first()
    if link:
        link.team_id = team_id
        link.team_name = team_name
        link.bot_token = bot_token
        link.webhook_url = webhook_url
        link.webhook_channel = webhook_channel
        link.webhook_channel_id = webhook_channel_id
        link.webhook_configuration_url = webhook_configuration_url
        link.is_active = True
        link.linked_at = datetime.utcnow()
    else:
        link = SlackLink(
            user_id=user_id,
            team_id=team_id,
            team_name=team_name,
            bot_token=bot_token,
            webhook_url=webhook_url,
            webhook_channel=webhook_channel,
            webhook_channel_id=webhook_channel_id,
            webhook_configuration_url=webhook_configuration_url,
            is_active=True,
            linked_at=datetime.utcnow(),
        )
        db.add(link)

    db.commit()
    return link
