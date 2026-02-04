-- Add user-configurable realtime interval to alerts
-- Safe to run multiple times due to IF NOT EXISTS guard.

ALTER TABLE alerts
  ADD COLUMN IF NOT EXISTS schedule_interval_minutes INTEGER NOT NULL DEFAULT 15;
