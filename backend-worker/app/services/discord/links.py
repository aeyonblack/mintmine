"""
Helpers for managing Discord guild/channel links.
"""

from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.discord import DiscordLink


def get_active_link_by_user_id(db: Session, user_id) -> Optional[DiscordLink]:
    return (
        db.query(DiscordLink)
        .filter(DiscordLink.user_id == user_id, DiscordLink.is_active == True)
        .first()
    )


def upsert_link(
    db: Session,
    user_id,
    guild_id: str,
    channel_id: str,
    guild_name: Optional[str] = None,
    channel_name: Optional[str] = None,
    discord_user_id: Optional[str] = None,
    discord_username: Optional[str] = None,
) -> DiscordLink:
    link = db.query(DiscordLink).filter(DiscordLink.user_id == user_id).first()
    if link:
        link.guild_id = guild_id
        link.guild_name = guild_name
        link.channel_id = channel_id
        link.channel_name = channel_name
        link.discord_user_id = discord_user_id
        link.discord_username = discord_username
        link.is_active = True
        link.linked_at = datetime.utcnow()
    else:
        link = DiscordLink(
            user_id=user_id,
            guild_id=guild_id,
            guild_name=guild_name,
            channel_id=channel_id,
            channel_name=channel_name,
            discord_user_id=discord_user_id,
            discord_username=discord_username,
            is_active=True,
            linked_at=datetime.utcnow(),
        )
        db.add(link)

    db.commit()
    return link


def deactivate_link(db: Session, user_id) -> bool:
    link = db.query(DiscordLink).filter(DiscordLink.user_id == user_id).first()
    if not link:
        return False

    link.is_active = False
    link.updated_at = datetime.utcnow()
    db.commit()
    return True
