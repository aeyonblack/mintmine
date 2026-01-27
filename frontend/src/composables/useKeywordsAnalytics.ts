/**
 * Keywords Analytics Composable
 *
 * Fetches keyword analytics from the backend API.
 * Keywords are extracted ONCE per search from the original (unfiltered) results.
 * Does NOT re-fetch when filters are applied.
 */

import { ref, watch, type Ref } from 'vue'
import type { NormalizedResult } from '@/types/search'
import type { Keyword } from '@/mocks/keywordsMocks'

export interface KeywordsAnalyticsOptions {
  /** Original unfiltered search results (not affected by canvas filters) */
  results: Ref<NormalizedResult[]>
  /** Search query for context */
  query: Ref<string>
  /** Search completion ID - changes only when a new search completes */
  searchCompletionId: Ref<number>
}

/**
 * Fetch keyword analytics from backend - ONCE per search
 *
 * @param options - Results, query, and searchCompletionId refs
 * @returns Keyword list and loading state
 */
export function useKeywordsAnalytics(options: KeywordsAnalyticsOptions) {
  const { results, query, searchCompletionId } = options

  const loading = ref(false)
  const error = ref<string | null>(null)
  const keywords = ref<Keyword[]>([])

  // Track which search we've already fetched for
  let lastFetchedSearchId = -1

  /**
   * Fetch keywords from API
   */
  async function fetchKeywords() {
    // Skip if no results
    if (results.value.length === 0) {
      keywords.value = []
      return
    }

    // Skip if already loading
    if (loading.value) {
      return
    }

    // Skip if we've already fetched for this search
    if (searchCompletionId.value === lastFetchedSearchId) {
      return
    }

    lastFetchedSearchId = searchCompletionId.value
    loading.value = true
    error.value = null

    try {
      const response = await fetch('/api/analytics/keywords', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          results: results.value,
          query: query.value,
          time_range: null,
        }),
      })

      if (!response.ok) {
        if (response.status === 504) {
          throw new Error('Analysis timed out. Try with fewer results.')
        }
        throw new Error(`API error: ${response.status}`)
      }

      const data = await response.json()

      // Transform KeywordStat[] to Keyword[]
      keywords.value = (data.keywords || []).map((kw: any) => ({
        id: kw.id,
        word: kw.word,
        count: kw.count,  // Document frequency (unique docs)
        relevance: Math.round(kw.relevance),
        trend: kw.trend || 'stable',
        category: kw.category || 'general',
        total_occurrences: kw.total_occurrences || 0,  // Total mentions
      }))
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Unknown error'
      keywords.value = []
    } finally {
      loading.value = false
    }
  }

  /**
   * Watch searchCompletionId - fetch keywords ONLY when a new search completes
   * NOT when results.length changes (which happens on filtering)
   */
  watch(
    searchCompletionId,
    (newId) => {
      if (newId > 0) {
        fetchKeywords()
      }
    },
    { immediate: false }
  )

  // Also fetch if results are already present on mount (for page refresh scenarios)
  if (results.value.length > 0 && searchCompletionId.value > 0) {
    fetchKeywords()
  }

  return {
    keywords,
    loading,
    error,
  }
}
