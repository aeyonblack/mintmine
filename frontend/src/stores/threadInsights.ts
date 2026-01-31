/**
 * Thread Insights Store
 *
 * Centralized state management for thread insights (sentiment, keywords, AI summary).
 * Implements "fetch-once, read-many" pattern:
 * - Analysis triggers when thread is loaded
 * - Components read from store without triggering fetches
 * - Tab navigation does NOT re-trigger analysis
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { ThreadInsights } from '@/types/threadInsights'

export const useThreadInsights = defineStore('threadInsights', () => {
  // State
  const insights = ref<ThreadInsights | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const selectedKeywordId = ref<string | null>(null)

  // Track which thread has been analyzed to prevent redundant fetches
  let lastAnalyzedThreadKey = ''

  // Computed getters
  const hasInsights = computed(() => insights.value !== null)
  const hasSentiment = computed(() => insights.value?.sentiment !== null)
  const hasKeywords = computed(() =>
    insights.value?.keywords && insights.value.keywords.length > 0
  )
  const hasSummary = computed(() => Boolean(insights.value?.aiSummary))
  const commentCount = computed(() => insights.value?.sentiment ?
    insights.value.sentiment.positive +
    insights.value.sentiment.neutral +
    insights.value.sentiment.negative : 0
  )

  /**
   * Fetch insights for a thread.
   * Only fetches if this is a new thread (different source/id).
   *
   * @param source - Source platform (reddit, hackernews, producthunt)
   * @param itemId - Thread item ID
   * @param maxComments - Maximum comments to analyze
   * @param includeSummary - Whether to generate AI summary
   */
  async function fetchInsights(
    source: string,
    itemId: string,
    maxComments: number = 100,
    includeSummary: boolean = true
  ): Promise<void> {
    const threadKey = `${source}:${itemId}`

    // Skip if already loading
    if (loading.value) {
      return
    }

    // Skip if already analyzed this thread
    if (threadKey === lastAnalyzedThreadKey && insights.value !== null) {
      return
    }

    lastAnalyzedThreadKey = threadKey
    loading.value = true
    error.value = null

    try {
      const response = await fetch(
        `/api/threads/${source}/${itemId}/insights?max_comments=${maxComments}&include_summary=${includeSummary}`,
        {
          method: 'GET',
          headers: { 'Content-Type': 'application/json' },
        }
      )

      if (!response.ok) {
        if (response.status === 404) {
          throw new Error('Thread not found')
        }
        if (response.status === 504) {
          throw new Error('Analysis timed out. Try with fewer comments.')
        }
        throw new Error(`API error: ${response.status}`)
      }

      const data = await response.json()

      if (data.success && data.insights) {
        insights.value = {
          sentiment: data.insights.sentiment,
          keywords: data.insights.keywords.map((kw: any) => ({
            id: kw.word,
            word: kw.word,
            count: kw.count,
            relevance: kw.relevance,
            category: kw.category || 'general',
            trend: kw.trend || 'stable',
            total_occurrences: kw.total_occurrences || kw.count,
            timeline: kw.timeline || [],
          })),
          aiSummary: data.insights.ai_summary || null,
          leads: [], // Not implemented yet
        }
      } else {
        throw new Error(data.error || 'Failed to fetch insights')
      }
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Unknown error'
      insights.value = null
    } finally {
      loading.value = false
    }
  }

  /**
   * Reset insights state (e.g., when closing thread view)
   */
  function reset() {
    insights.value = null
    loading.value = false
    error.value = null
    selectedKeywordId.value = null
    lastAnalyzedThreadKey = ''
  }

  /**
   * Set selected keyword for filtering comments
   */
  function setSelectedKeyword(keywordId: string | null) {
    selectedKeywordId.value = keywordId
  }

  /**
   * Toggle selected keyword (deselect if already selected)
   */
  function toggleKeyword(keywordId: string) {
    selectedKeywordId.value = selectedKeywordId.value === keywordId ? null : keywordId
  }

  /**
   * Check if insights need to be fetched for a new thread
   */
  function needsAnalysis(source: string, itemId: string): boolean {
    const threadKey = `${source}:${itemId}`
    return threadKey !== lastAnalyzedThreadKey || insights.value === null
  }

  return {
    // State
    insights,
    loading,
    error,
    selectedKeywordId,

    // Computed
    hasInsights,
    hasSentiment,
    hasKeywords,
    hasSummary,
    commentCount,

    // Actions
    fetchInsights,
    reset,
    needsAnalysis,
    setSelectedKeyword,
    toggleKeyword,
  }
})
