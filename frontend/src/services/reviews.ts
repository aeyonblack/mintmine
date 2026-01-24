/**
 * Reviews Service
 *
 * Paginated review fetching for review mining mode.
 */

import { get, ENDPOINTS } from './api'
import type { NormalizedResult } from '@/types/search'

export interface PaginatedReviewsResponse {
  reviews: NormalizedResult[]
  next_cursor: string | null
  has_more: boolean
  total_fetched: number
}

export interface FetchReviewsParams {
  app_id: string
  source: 'googleplay' | 'appstore'
  limit?: number
  cursor?: string | null
}

/**
 * Fetch paginated reviews for an app.
 *
 * @param params - Request parameters
 * @param signal - Optional abort signal
 * @returns Paginated review response
 */
export async function fetchReviews(
  params: FetchReviewsParams,
  signal?: AbortSignal
): Promise<PaginatedReviewsResponse> {
  const { app_id, source, limit = 50, cursor } = params

  const queryParams = new URLSearchParams({
    app_id,
    source,
    limit: limit.toString(),
  })

  if (cursor) {
    queryParams.append('cursor', cursor)
  }

  const url = `${ENDPOINTS.reviews}?${queryParams.toString()}`

  return get<PaginatedReviewsResponse>(url, { signal })
}
