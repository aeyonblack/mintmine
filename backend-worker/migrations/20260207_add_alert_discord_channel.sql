-- Add discord_enabled to alerts
ALTER TABLE alerts
ADD COLUMN IF NOT EXISTS discord_enabled BOOLEAN NOT NULL DEFAULT FALSE;
