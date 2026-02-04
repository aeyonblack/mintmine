-- Add user-configurable scheduling fields to alerts
-- Safe to run multiple times due to IF NOT EXISTS guards.

ALTER TABLE alerts
  ADD COLUMN IF NOT EXISTS schedule_hour INTEGER NOT NULL DEFAULT 9,
  ADD COLUMN IF NOT EXISTS schedule_minute INTEGER NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS schedule_weekday INTEGER NULL;

-- Optional: If you want stricter validation at the DB layer, add CHECK constraints.
-- (PostgreSQL doesn't support IF NOT EXISTS for constraints, so use a DO block if needed.)
-- Example:
-- ALTER TABLE alerts ADD CONSTRAINT alerts_schedule_hour_check CHECK (schedule_hour BETWEEN 0 AND 23);
-- ALTER TABLE alerts ADD CONSTRAINT alerts_schedule_minute_check CHECK (schedule_minute BETWEEN 0 AND 59);
-- ALTER TABLE alerts ADD CONSTRAINT alerts_schedule_weekday_check CHECK (schedule_weekday IS NULL OR schedule_weekday BETWEEN 0 AND 6);
