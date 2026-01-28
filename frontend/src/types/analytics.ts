/**
 * Analytics Types
 *
 * Shared shapes for keyword and feature analytics.
 */

export type KeywordCategory = 'feature' | 'pain' | 'general' | 'competitor'
export type TrendDirection = 'up' | 'down' | 'stable'
export type KeywordFilterType = 'all' | 'single' | 'phrases'
export type KeywordTrendRange = 'week' | '2weeks' | 'month' | 'max'

export interface KeywordStat {
  id: string
  word: string
  count: number
  relevance: number
  trend: TrendDirection
  category: KeywordCategory
  total_occurrences?: number
  timeline?: Array<{ date: string; count: number }>
}

export interface KeywordTrendPoint {
  date: string
  count: number
}

export type KeywordTrends = Record<string, KeywordTrendPoint[]>

export interface FeatureRequestStat {
  id: string
  title: string
  count: number
  growth: number
  category?: string
  examples: string[]
}

export interface KeywordAnalyticsResponse {
  keywords: KeywordStat[]
  window_days: number
  note?: string
  keyword_trends?: KeywordTrends
}

export interface FeatureAnalyticsResponse {
  features: FeatureRequestStat[]
  window_days: number
  note?: string
}
