/**
 * Threads Service
 *
 * API layer for thread detail operations.
 */
import { get } from './api'
import type { ThreadDetailResponse, ThreadSource } from '@/types/thread'
import type { ThreadSentiment, ThreadKeyword } from '@/types/threadInsights'

export interface ThreadInsightsResponse {
  success: boolean
  insights?: {
    sentiment: ThreadSentiment
    keywords: Array<
      ThreadKeyword & {
        total_occurrences?: number
        timeline?: Array<Record<string, unknown>>
      }
    >
    ai_summary?: string | null
  }
  error?: string | null
  message: string
}

/**
 * Fetch thread detail by source and item ID.
 *
 * @param source - Source platform (reddit, hackernews, producthunt)
 * @param itemId - Source-specific item identifier
 * @param maxComments - Maximum comments to fetch (default: 100)
 * @returns ThreadDetailResponse with post and nested comments
 */
export async function fetchThreadDetail(
    source: ThreadSource,
    itemId: string,
    maxComments = 100,
    signal?: AbortSignal
): Promise<ThreadDetailResponse> {
    const params = new URLSearchParams({ max_comments: String(maxComments) })
    return get<ThreadDetailResponse>(
        `/api/threads/${source}/${itemId}?${params}`,
        { signal }
    )
}

export async function fetchThreadInsights(
    source: ThreadSource,
    itemId: string,
    maxComments = 100,
    includeSummary = true,
    signal?: AbortSignal
): Promise<ThreadInsightsResponse> {
    const params = new URLSearchParams({
        max_comments: String(maxComments),
        include_summary: String(includeSummary),
    })

    return get<ThreadInsightsResponse>(
        `/api/threads/${source}/${itemId}/insights?${params.toString()}`,
        { signal }
    )
}
