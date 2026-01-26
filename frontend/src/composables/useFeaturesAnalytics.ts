/**
 * Features Analytics Composable
 *
 * Fetches feature request analytics from the backend API.
 */

import { ref, watch, type Ref } from 'vue'
import type { NormalizedResult } from '@/types/search'
import type { FeatureRequest } from '@/mocks/keywordsMocks'

export interface FeaturesAnalyticsOptions {
  results: Ref<NormalizedResult[]>
  query: Ref<string>
}

/**
 * Fetch feature analytics from backend
 *
 * @param options - Results and query refs
 * @returns Feature list and loading state
 */
export function useFeaturesAnalytics(options: FeaturesAnalyticsOptions) {
  const { results, query } = options

  const loading = ref(false)
  const error = ref<string | null>(null)
  const features = ref<FeatureRequest[]>([])

  /**
   * Fetch features from API
   */
  async function fetchFeatures() {
    // Skip if no results
    if (results.value.length === 0) {
      features.value = []
      return
    }

    loading.value = true
    error.value = null

    try {
      const response = await fetch('/api/analytics/features', {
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

      // Transform FeatureRequestStat[] to FeatureRequest[]
      features.value = (data.features || []).map((feat: any) => ({
        id: feat.id,
        title: feat.title,
        count: feat.count,
        growth: feat.growth || 0,
        category: feat.category,
        examples: feat.examples || [],
      }))
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Unknown error'
      features.value = []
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
      fetchFeatures()
    },
    { immediate: true }
  )

  return {
    features,
    loading,
    error,
  }
}
