/**
 * Analytics Service
 *
 * Provides keyword and feature analytics for the Search Canvas.
 */
import { post, ENDPOINTS } from './api'
import type { NormalizedResult, TimeRange } from '@/types/search'
import type {
  KeywordAnalyticsResponse,
  FeatureAnalyticsResponse,
} from '@/types/analytics'

export interface AnalyticsRequest {
  query: string
  results: NormalizedResult[]
  time_range?: TimeRange
}

export async function getKeywordAnalytics(
  request: AnalyticsRequest
): Promise<KeywordAnalyticsResponse> {
  return post<KeywordAnalyticsResponse>(ENDPOINTS.analyticsKeywords, request)
}

export async function getFeatureAnalytics(
  request: AnalyticsRequest
): Promise<FeatureAnalyticsResponse> {
  return post<FeatureAnalyticsResponse>(ENDPOINTS.analyticsFeatures, request)
}
