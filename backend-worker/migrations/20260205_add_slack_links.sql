-- Add slack_links table for Slack workspace/channel mapping
CREATE TABLE IF NOT EXISTS slack_links (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL UNIQUE,
  team_id VARCHAR(64),
  team_name VARCHAR(255),
  bot_token TEXT,
  webhook_url TEXT,
  webhook_channel VARCHAR(255),
  webhook_channel_id VARCHAR(64),
  webhook_configuration_url TEXT,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  linked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_slack_links_team ON slack_links(team_id);
