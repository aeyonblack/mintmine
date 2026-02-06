-- Add slack_enabled to alerts
ALTER TABLE alerts
ADD COLUMN IF NOT EXISTS slack_enabled BOOLEAN NOT NULL DEFAULT FALSE;
