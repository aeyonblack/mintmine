/**
 * Analytics Types
 *
 * Shared shapes for keyword and feature analytics.
 */

export type KeywordCategory = 'feature' | 'pain' | 'general' | 'competitor'
export type TrendDirection = 'up' | 'down' | 'stable'
export type KeywordFilterType = 'all' | 'single' | 'phrases'

export interface KeywordStat {
  id: string
  word: string
  count: number
  relevance: number
  trend: TrendDirection
  category: KeywordCategory
}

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
}

export interface FeatureAnalyticsResponse {
  features: FeatureRequestStat[]
  window_days: number
  note?: string
}
