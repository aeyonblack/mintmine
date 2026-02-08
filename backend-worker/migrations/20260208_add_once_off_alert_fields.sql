-- Add once-off metadata to alerts
ALTER TABLE alerts
ADD COLUMN IF NOT EXISTS is_once_off BOOLEAN NOT NULL DEFAULT FALSE;

ALTER TABLE alerts
ADD COLUMN IF NOT EXISTS trigger_channel VARCHAR(20);
