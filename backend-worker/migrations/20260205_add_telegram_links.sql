-- Add telegram_links table for Telegram chat mapping
CREATE TABLE IF NOT EXISTS telegram_links (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL UNIQUE,
  chat_id VARCHAR(64) NOT NULL,
  chat_type VARCHAR(32),
  username VARCHAR(255),
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  linked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_telegram_links_chat_id ON telegram_links(chat_id);
