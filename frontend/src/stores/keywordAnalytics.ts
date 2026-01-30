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
import type { NormalizedResult, TimeRange } from '@/types/search'
import type { Keyword } from '@/mocks/keywordsMocks'
import type { KeywordFilterType, KeywordTrendRange, KeywordTrends } from '@/types/analytics'

export const useKeywordAnalytics = defineStore('keywordAnalytics', () => {
  // State
  const keywords = ref<Keyword[]>([])
  const keywordTrends = ref<KeywordTrends>({})
  const loading = ref(false)
  const error = ref<string | null>(null)
  const keywordFilter = ref<KeywordFilterType>('all')
  const trendRange = ref<KeywordTrendRange>('max')
  const trendVisibleKeywords = ref<string[]>([])
  const trendShowAllKeywords = ref(false)
  const trendUiSignature = ref<string | null>(null)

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
    searchId: number,
    timeRange?: TimeRange
  ): Promise<void> {
    // Skip if no results
    if (results.length === 0) {
      keywords.value = []
      keywordTrends.value = {}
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
          time_range: timeRange ?? null,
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
        timeline: kw.timeline || [], // Weekly trend data
      }))
      keywordTrends.value = data.keyword_trends || {}
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Unknown error'
      keywords.value = []
      keywordTrends.value = {}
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
    keywordTrends.value = {}
    loading.value = false
    error.value = null
    lastAnalyzedSearchId = -1
    trendRange.value = 'max'
    keywordFilter.value = 'all'
    trendVisibleKeywords.value = []
    trendShowAllKeywords.value = false
    trendUiSignature.value = null
  }

  /**
   * Check if analysis is needed for a given search ID.
   * Useful for conditional triggering.
   */
  function needsAnalysis(searchId: number): boolean {
    return searchId > lastAnalyzedSearchId
  }

  /**
   * Force re-analyze keywords even if same search ID.
   * Used when pagination loads more results.
   */
  async function forceReanalyze(
    results: NormalizedResult[],
    query: string,
    timeRange?: TimeRange
  ): Promise<void> {
    // Skip if no results or already loading
    if (results.length === 0 || loading.value) {
      return
    }

    loading.value = true
    error.value = null

    try {
      const response = await fetch('/api/analytics/keywords', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          results,
          query,
          time_range: timeRange ?? null,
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
        count: kw.count,
        relevance: Math.round(kw.relevance),
        trend: kw.trend || 'stable',
        category: kw.category || 'general',
        total_occurrences: kw.total_occurrences || 0,
        timeline: kw.timeline || [],
      }))
      keywordTrends.value = data.keyword_trends || {}
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Unknown error'
      keywords.value = []
      keywordTrends.value = {}
    } finally {
      loading.value = false
    }
  }

  function setKeywordFilter(value: KeywordFilterType) {
    keywordFilter.value = value
  }

  function setTrendRange(value: KeywordTrendRange) {
    trendRange.value = value
  }

  function initTrendUi(signature: string, availableKeywords: string[], defaults: string[]) {
    if (!signature || availableKeywords.length === 0) return

    if (trendUiSignature.value !== signature) {
      trendUiSignature.value = signature
      trendVisibleKeywords.value = defaults
      trendShowAllKeywords.value = false
      return
    }

    const availableSet = new Set(availableKeywords)
    const filtered = trendVisibleKeywords.value.filter((keyword) => availableSet.has(keyword))
    if (filtered.length !== trendVisibleKeywords.value.length) {
      trendVisibleKeywords.value = filtered
    }
  }

  function setTrendVisibleKeywords(value: string[]) {
    trendVisibleKeywords.value = value
  }

  function setTrendShowAllKeywords(value: boolean) {
    trendShowAllKeywords.value = value
  }

  return {
    // State (read-only for consumers)
    keywords,
    keywordTrends,
    loading,
    error,
    keywordFilter,
    trendRange,
    trendVisibleKeywords,
    trendShowAllKeywords,

    // Computed getters
    hasKeywords,
    keywordCount,
    trendingUpCount,
    topKeyword,

    // Actions
    analyzeKeywords,
    forceReanalyze,
    reset,
    needsAnalysis,
    setKeywordFilter,
    setTrendRange,
    initTrendUi,
    setTrendVisibleKeywords,
    setTrendShowAllKeywords,
  }
})
