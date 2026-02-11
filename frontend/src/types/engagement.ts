export type EngagementRange = '7d' | '14d' | '30d' | '60d'

export interface EngagementOverview {
  range: EngagementRange
  days: number
  alerts_total: number
  active_alerts: number
  runs_total: number
  runs_completed: number
  runs_failed: number
  run_success_rate: number
  notifications_sent: number
  notifications_failed: number
  delivery_success_rate: number
  unique_results_viewed: number
  top_channel: string | null
}

export interface EngagementTimeSeriesPoint {
  date: string
  runs_total: number
  runs_completed: number
  runs_failed: number
  notifications_sent: number
  notifications_failed: number
  ui_events: number
}

export interface EngagementTimeSeriesResponse {
  range: EngagementRange
  days: number
  points: EngagementTimeSeriesPoint[]
}

export interface EngagementChannelItem {
  channel: string
  notifications_sent: number
  notifications_failed: number
  delivery_success_rate: number
  runs_triggered: number
}

export interface EngagementChannelsResponse {
  range: EngagementRange
  days: number
  channels: EngagementChannelItem[]
}

export interface EngagementActivityItem {
  id: string
  event_name: string
  source: string
  platform: string
  entity_type: string | null
  entity_id: string | null
  metadata: Record<string, unknown>
  created_at: string
}

export interface EngagementActivityResponse {
  range: EngagementRange
  days: number
  items: EngagementActivityItem[]
  event_counts: Record<string, number>
}

export interface EngagementEventCreateRequest {
  event_name: string
  source?: string
  platform?: string
  entity_type?: string
  entity_id?: string
  metadata?: Record<string, unknown>
}
