/**
 * Keyword Analytics Store
 *
 * Centralized state management for keyword analysis results.
 * Implements "fetch-once, read-many" pattern:
 * - Analysis triggers ONLY when a new search completes
 * - Components read from store without triggering fetches
 * - Tab navigation does NOT re-trigger analysis
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { NormalizedResult } from '@/types/search'
import type { KeywordFilterType } from '@/types/analytics'
import type { Keyword } from '@/mocks/keywordsMocks'

export const useKeywordAnalytics = defineStore('keywordAnalytics', () => {
  // State
  const keywords = ref<Keyword[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)
  const keywordFilter = ref<KeywordFilterType>('all')

  // Track which search has been analyzed to prevent redundant fetches
  let lastAnalyzedSearchId = -1

  // Computed getters
  const hasKeywords = computed(() => keywords.value.length > 0)
  const keywordCount = computed(() => keywords.value.length)
  const trendingUpCount = computed(() =>
    keywords.value.filter((k) => k.trend === 'up').length
  )
  const topKeyword = computed(() => {
    if (keywords.value.length === 0) return null
    return [...keywords.value].sort((a, b) => b.count - a.count)[0] ?? null
  })

  /**
   * Analyze keywords from search results.
   * Only fetches if this is a new search (searchId > lastAnalyzedSearchId).
   *
   * @param results - Search results to analyze
   * @param query - Search query for context
   * @param searchId - Unique search completion ID
   */
  async function analyzeKeywords(
    results: NormalizedResult[],
    query: string,
    searchId: number
  ): Promise<void> {
    // Skip if no results
    if (results.length === 0) {
      keywords.value = []
      return
    }

    // Skip if already loading
    if (loading.value) {
      return
    }

    // Skip if already analyzed this search (prevents redundant fetches)
    if (searchId <= lastAnalyzedSearchId) {
      return
    }

    lastAnalyzedSearchId = searchId
    loading.value = true
    error.value = null

    try {
      const response = await fetch('/api/analytics/keywords', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          results,
          query,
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
        count: kw.count, // Document frequency (unique docs)
        relevance: Math.round(kw.relevance),
        trend: kw.trend || 'stable',
        category: kw.category || 'general',
        total_occurrences: kw.total_occurrences || 0, // Total mentions
      }))
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Unknown error'
      keywords.value = []
    } finally {
      loading.value = false
    }
  }

  /**
   * Reset store state.
   * Called when starting a new search or clearing results.
   */
  function reset() {
    keywords.value = []
    loading.value = false
    error.value = null
    lastAnalyzedSearchId = -1
  }

  function setKeywordFilter(value: KeywordFilterType) {
    keywordFilter.value = value
  }

  /**
   * Check if analysis is needed for a given search ID.
   * Useful for conditional triggering.
   */
  function needsAnalysis(searchId: number): boolean {
    return searchId > lastAnalyzedSearchId
  }

  return {
    // State (read-only for consumers)
    keywords,
    loading,
    error,
    keywordFilter,

    // Computed getters
    hasKeywords,
    keywordCount,
    trendingUpCount,
    topKeyword,

    // Actions
    analyzeKeywords,
    reset,
    needsAnalysis,
    setKeywordFilter,
  }
})
