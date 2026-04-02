/**
 * Alert Types
 *
 * Mirrors the backend AlertCreate / AlertResponse / AlertRunResponse schemas.
 */

export interface AlertFilters {
  subreddits?: string[]
  min_engagement?: number
  time_range?: 'day' | 'week' | 'month'
}

export interface AlertCreate {
  name: string
  query: string
  sources: string[]
  mode: 'keyword' | 'conversation' | 'review_mining'
  frequency: 'daily' | 'weekly' | 'realtime'
  schedule_time?: string
  schedule_day?: 'monday' | 'tuesday' | 'wednesday' | 'thursday' | 'friday' | 'saturday' | 'sunday'
  schedule_interval_minutes?: 60 | 180 | 300 | 420
  filters: AlertFilters
  email_enabled: boolean
  telegram_enabled: boolean
  whatsapp_enabled: boolean
  slack_enabled: boolean
  discord_enabled: boolean
  is_once_off?: boolean
  trigger_channel?: 'telegram' | 'slack' | 'discord' | 'web' | null
  timezone: string
}

export interface Alert {
  id: string
  user_id: string
  name: string
  query: string
  sources: string[]
  mode: 'keyword' | 'conversation' | 'review_mining'
  frequency: 'daily' | 'weekly' | 'realtime'
  schedule_time: string
  schedule_day: string | null
  schedule_interval_minutes: number
  filters: AlertFilters
  enabled: boolean
  is_once_off: boolean
  trigger_channel: 'telegram' | 'slack' | 'discord' | 'web' | null
  email_enabled: boolean
  telegram_enabled: boolean
  whatsapp_enabled: boolean
  slack_enabled: boolean
  discord_enabled: boolean
  next_run_at: string
  last_run_at: string | null
  total_results_sent: number
  created_at: string
  updated_at: string
}

export interface AlertRun {
  id: string
  alert_id: string
  /** Present only when fetched via the /runs aggregate endpoint */
  alert_name?: string
  results_found: number
  results_sent: number
  status: 'success' | 'no_results' | 'error'
  error_message: string | null
  execution_time_ms: number | null
  started_at: string
  completed_at: string | null
}

export interface AlertTrackingItem {
  alert_id: string
  alert_name: string
  enabled: boolean
  frequency: 'daily' | 'weekly' | 'realtime'
  mention_count_current: number
  mention_count_previous: number
  mention_delta: number
  mention_change_pct: number
  trend_direction: 'up' | 'down' | 'flat'
  runs_current: number
  successful_runs_current: number
  run_success_rate: number
  avg_mentions_per_run: number
  channels_enabled: string[]
  keywords_tracked: string[]
  keyword_stats: AlertKeywordTrackingItem[]
  last_run_at: string | null
  next_run_at: string | null
}

export interface AlertKeywordTrackingItem {
  keyword: string
  hits_current: number
  hits_previous: number
  hit_delta: number
  hit_change_pct: number
  trend_direction: 'up' | 'down' | 'flat'
}

export interface AlertTrackingResponse {
  window_days: number
  generated_at: string
  items: AlertTrackingItem[]
}

export interface AlertUpdate {
  name?: string
  query?: string
  sources?: string[]
  frequency?: 'daily' | 'weekly' | 'realtime'
  schedule_time?: string
  schedule_day?: 'monday' | 'tuesday' | 'wednesday' | 'thursday' | 'friday' | 'saturday' | 'sunday'
  schedule_interval_minutes?: 60 | 180 | 300 | 420
  filters?: AlertFilters
  enabled?: boolean
  email_enabled?: boolean
  telegram_enabled?: boolean
  whatsapp_enabled?: boolean
  slack_enabled?: boolean
  discord_enabled?: boolean
  timezone?: string
}
