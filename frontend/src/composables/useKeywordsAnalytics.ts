/**
 * Keywords Analytics Composable
 *
 * Fetches keyword analytics from the backend API.
 * Uses existing TF-IDF + semantic relevance extraction.
 */

import { computed, ref, watch, type Ref } from 'vue'
import type { NormalizedResult } from '@/types/search'
import type { Keyword } from '@/mocks/keywordsMocks'

export interface KeywordsAnalyticsOptions {
  results: Ref<NormalizedResult[]>
  query: Ref<string>
}

/**
 * Fetch keyword analytics from backend
 *
 * @param options - Results and query refs
 * @returns Keyword list and loading state
 */
export function useKeywordsAnalytics(options: KeywordsAnalyticsOptions) {
  const { results, query } = options

  const loading = ref(false)
  const error = ref<string | null>(null)
  const keywords = ref<Keyword[]>([])

  /**
   * Fetch keywords from API
   */
  async function fetchKeywords() {
    // Skip if no results
    if (results.value.length === 0) {
      keywords.value = []
      return
    }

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
      }))
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Unknown error'
      keywords.value = []
    } finally {
      loading.value = false
    }
  }

  /**
   * Fetch when results change
   */
  watch(
    () => results.value.length,
    () => {
      fetchKeywords()
    },
    { immediate: true }
  )

  return {
    keywords,
    loading,
    error,
  }
}
