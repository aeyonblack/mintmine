-- Persist user subreddit favorites in the users profile record.
ALTER TABLE users
ADD COLUMN IF NOT EXISTS favorite_subreddits JSONB NOT NULL DEFAULT '[]'::jsonb;
