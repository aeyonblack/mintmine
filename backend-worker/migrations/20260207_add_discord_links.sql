-- Add discord_links table for Discord guild/channel mapping
CREATE TABLE IF NOT EXISTS discord_links (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL UNIQUE,
  guild_id VARCHAR(64) NOT NULL,
  guild_name VARCHAR(255),
  channel_id VARCHAR(64) NOT NULL,
  channel_name VARCHAR(255),
  discord_user_id VARCHAR(64),
  discord_username VARCHAR(255),
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  linked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_discord_links_guild ON discord_links(guild_id);
CREATE INDEX IF NOT EXISTS idx_discord_links_channel ON discord_links(channel_id);
