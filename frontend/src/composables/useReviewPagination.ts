/**
 * Review Pagination Composable
 *
 * Manages infinite scroll pagination for review mining mode.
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

export function useReviewPagination() {
  // State
  const reviews = ref<NormalizedResult[]>([])
  const isLoading = ref(false)
  const hasMore = ref(true)
  const error = ref<Error | null>(null)
  const cursor = ref<string | null>(null)
  const currentParams = ref<Omit<FetchReviewsParams, 'cursor'> | null>(null)

  // Abort controller for cancellation
  let abortController: AbortController | null = null

  // Computed
  const totalLoaded = computed(() => reviews.value.length)

  /**
   * Initialize pagination with new search
   */
  async function initialize(params: Omit<FetchReviewsParams, 'cursor'>, initialLimit = 100) {
    console.log('[useReviewPagination] Initializing with:', params)

    // Reset state
    reviews.value = []
    cursor.value = null
    hasMore.value = true
    error.value = null
    currentParams.value = params

    // Fetch initial batch
    await loadMore(initialLimit)
  }

  /**
   * Load next batch of reviews
   */
  async function loadMore(limit = 50) {
    if (!hasMore.value || isLoading.value || !currentParams.value) {
      console.log('[useReviewPagination] Skipping load:', { hasMore: hasMore.value, isLoading: isLoading.value, hasParams: !!currentParams.value })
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
      const response = await fetchReviews(
        {
          ...currentParams.value,
          cursor: cursor.value,
          limit,
        },
        abortController.signal
      )

      console.log('[useReviewPagination] Loaded:', {
        fetched: response.total_fetched,
        hasMore: response.has_more,
        totalNow: reviews.value.length + response.reviews.length
      })

      // Append new reviews
      reviews.value = [...reviews.value, ...response.reviews]

      // Update pagination state
      cursor.value = response.next_cursor
      hasMore.value = response.has_more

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
    cursor.value = null
    hasMore.value = true
    error.value = null
    isLoading.value = false
    currentParams.value = null

    if (abortController) {
      abortController.abort()
      abortController = null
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
  }
}
