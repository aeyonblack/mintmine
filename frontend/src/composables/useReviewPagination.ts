/**
 * Review Pagination Composable
 *
 * Manages infinite scroll pagination for review mining mode.
 * Uses a buffering strategy to create a proper chronological feed across multiple sources.
 */

import { ref, computed, type Ref } from 'vue'
import { fetchReviews, type FetchReviewsParams } from '@/services/reviews'
import type { NormalizedResult } from '@/types/search'

export interface ReviewPaginationState {
  reviews: Ref<NormalizedResult[]>
  isLoading: Ref<boolean>
  hasMore: Ref<boolean>
  error: Ref<Error | null>
  totalLoaded: Ref<number>
}

export interface SourceConfig {
  app_id: string
  source: 'googleplay' | 'appstore'
}

interface SourceState {
  cursor: string | null
  hasMore: boolean
  buffer: NormalizedResult[] // Buffer of fetched but not yet displayed reviews
}

export function useReviewPagination() {
  // State
  const reviews = ref<NormalizedResult[]>([]) // Reviews currently displayed to user
  const isLoading = ref(false)
  const hasMore = ref(true)
  const error = ref<Error | null>(null)

  // Track state per source
  const sourcesConfig = ref<SourceConfig[]>([])
  const sourceStates = ref<Map<string, SourceState>>(new Map())

  // Buffer settings
  const BUFFER_THRESHOLD = 100 // Refill buffer when it drops below this
  const FETCH_SIZE = 150 // Fetch this many from each source when refilling

  // Abort controller for cancellation
  let abortController: AbortController | null = null

  // Computed
  const totalLoaded = computed(() => reviews.value.length)

  /**
   * Generate a unique key for a source
   */
  function getSourceKey(config: SourceConfig): string {
    return `${config.source}:${config.app_id}`
  }

  /**
   * Get total buffered reviews across all sources
   */
  function getTotalBuffered(): number {
    let total = 0
    for (const state of sourceStates.value.values()) {
      total += state.buffer.length
    }
    return total
  }

  /**
   * Sort reviews by date (newest first)
   */
  function sortByDate(reviews: NormalizedResult[]): NormalizedResult[] {
    return reviews.sort((a, b) => {
      const dateA = new Date(a.date).getTime()
      const dateB = new Date(b.date).getTime()
      return dateB - dateA
    })
  }

  /**
   * Fetch reviews from all sources to fill the buffer
   */
  async function fillBuffer() {
    const fetchPromises = sourcesConfig.value
      .map((config) => {
        const key = getSourceKey(config)
        const state = sourceStates.value.get(key)

        // Skip sources that have no more data
        if (!state || !state.hasMore) {
          return null
        }

        return fetchReviews(
          {
            app_id: config.app_id,
            source: config.source,
            cursor: state.cursor,
            limit: FETCH_SIZE,
          },
          abortController?.signal
        ).then((response) => ({
          key,
          config,
          response,
        }))
      })
      .filter((p) => p !== null)

    if (fetchPromises.length === 0) {
      return
    }

    const results = await Promise.all(fetchPromises)

    for (const result of results) {
      if (!result) continue

      const { key, response } = result
      const state = sourceStates.value.get(key)

      if (state) {
        // Add new reviews to buffer and sort by date
        state.buffer.push(...response.reviews)
        state.buffer = sortByDate(state.buffer)
        state.cursor = response.next_cursor
        state.hasMore = response.has_more

        console.log(`[useReviewPagination] Filled buffer for ${key}:`, {
          fetched: response.reviews.length,
          bufferSize: state.buffer.length,
          hasMore: state.hasMore,
        })
      }
    }
  }

  /**
   * Initialize pagination with new search (supports multiple sources)
   */
  async function initialize(sources: SourceConfig | SourceConfig[], initialLimit = 100) {
    const sourceArray = Array.isArray(sources) ? sources : [sources]
    console.log('[useReviewPagination] Initializing with sources:', sourceArray)

    // Reset state
    reviews.value = []
    hasMore.value = true
    error.value = null
    sourcesConfig.value = sourceArray
    sourceStates.value = new Map()

    // Initialize state for each source
    for (const source of sourceArray) {
      const key = getSourceKey(source)
      sourceStates.value.set(key, {
        cursor: null,
        hasMore: true,
        buffer: [],
      })
    }

    // Fill buffer and display initial reviews
    await loadMore(initialLimit)
  }

  /**
   * Load next batch of reviews from the buffer (fetch more if needed)
   */
  async function loadMore(limit = 50) {
    if (!hasMore.value || isLoading.value || sourcesConfig.value.length === 0) {
      console.log('[useReviewPagination] Skipping load:', {
        hasMore: hasMore.value,
        isLoading: isLoading.value,
        hasSources: sourcesConfig.value.length > 0,
      })
      return
    }

    // Cancel any in-flight request
    if (abortController) {
      abortController.abort()
    }

    abortController = new AbortController()
    isLoading.value = true
    error.value = null

    try {
      // Check if we need to refill buffers
      const totalBuffered = getTotalBuffered()
      const anySourceHasMore = Array.from(sourceStates.value.values()).some((s) => s.hasMore)

      if (totalBuffered < BUFFER_THRESHOLD && anySourceHasMore) {
        console.log('[useReviewPagination] Buffer low, refilling...', {
          buffered: totalBuffered,
          threshold: BUFFER_THRESHOLD,
        })
        await fillBuffer()
      }

      // Merge all buffers together
      const allBuffered: NormalizedResult[] = []
      for (const state of sourceStates.value.values()) {
        allBuffered.push(...state.buffer)
      }

      // Sort all buffered reviews by date
      const sortedBuffer = sortByDate(allBuffered)

      // Take the requested number of reviews
      const reviewsToDisplay = sortedBuffer.slice(0, limit)

      // Remove displayed reviews from individual source buffers
      const displayedIds = new Set(reviewsToDisplay.map((r) => r.id))
      for (const state of sourceStates.value.values()) {
        state.buffer = state.buffer.filter((r) => !displayedIds.has(r.id))
      }

      // Append to displayed reviews
      reviews.value = [...reviews.value, ...reviewsToDisplay]

      // Update hasMore: we have more if any buffer has reviews OR any source can fetch more
      const stillBuffered = getTotalBuffered()
      const canFetchMore = Array.from(sourceStates.value.values()).some((s) => s.hasMore)
      hasMore.value = stillBuffered > 0 || canFetchMore

      console.log('[useReviewPagination] Loaded reviews:', {
        displayed: reviewsToDisplay.length,
        totalDisplayed: reviews.value.length,
        stillBuffered,
        canFetchMore,
        hasMore: hasMore.value,
      })
    } catch (err) {
      if ((err as Error).name !== 'AbortError') {
        console.error('[useReviewPagination] Error loading reviews:', err)
        error.value = err as Error
      }
    } finally {
      isLoading.value = false
      abortController = null
    }
  }

  /**
   * Reset pagination
   */
  function reset() {
    reviews.value = []
    hasMore.value = true
    error.value = null
    isLoading.value = false
    sourcesConfig.value = []
    sourceStates.value = new Map()

    if (abortController) {
      abortController.abort()
      abortController = null
    }
  }

  /**
   * Get debug info about buffer state
   */
  function getBufferStats() {
    const stats: Record<string, any> = {}
    for (const [key, state] of sourceStates.value.entries()) {
      stats[key] = {
        buffered: state.buffer.length,
        hasMore: state.hasMore,
        cursor: state.cursor ? 'present' : 'none',
      }
    }
    return {
      totalBuffered: getTotalBuffered(),
      totalDisplayed: reviews.value.length,
      sources: stats,
    }
  }

  return {
    // State
    reviews,
    isLoading,
    hasMore,
    error,
    totalLoaded,

    // Methods
    initialize,
    loadMore,
    reset,
    getBufferStats,
  }
}
