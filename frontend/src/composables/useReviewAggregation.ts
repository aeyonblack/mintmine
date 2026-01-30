/**
 * Review Aggregation Composable
 *
 * Transforms app review results into rating distribution by week.
 * Provides separate data for App Store and Google Play.
 * Uses weekly aggregation for cleaner visualization.
 */

import { computed, type Ref } from 'vue'
import type { NormalizedResult } from '@/types/search'

export interface RatingTrendPoint {
  week: string // ISO week start date (YYYY-MM-DD)
  weekLabel: string // Display label like "Jan 15"
  appStoreAvg: number | null
  appStoreCount: number
  googlePlayAvg: number | null
  googlePlayCount: number
}

export interface ReviewAggregationOptions {
  results: Ref<NormalizedResult[]>
}

/**
 * Get ISO week start date (Monday) for a given date
 */
function getWeekStart(dateStr: string): string {
  const date = new Date(dateStr)
  const day = date.getDay()
  const diff = date.getDate() - day + (day === 0 ? -6 : 1) // Adjust for Sunday
  const weekStart = new Date(date.setDate(diff))
  return weekStart.toISOString().split('T')[0]!
}

/**
 * Format week label like "Jan 15"
 */
function formatWeekLabel(dateStr: string): string {
  const date = new Date(dateStr)
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
  return `${months[date.getMonth()]} ${date.getDate()}`
}

/**
 * Aggregate app reviews into rating trends by week
 */
export function useReviewAggregation(options: ReviewAggregationOptions) {
  const { results } = options

  /**
   * Rating trends aggregated by week
   */
  const ratingTrends = computed<RatingTrendPoint[]>(() => {
    if (!results.value || results.value.length === 0) {
      return []
    }

    // Filter to only review sources
    const reviewResults = results.value.filter(
      (r) => r.source === 'appstore' || r.source === 'googleplay'
    )

    if (reviewResults.length === 0) {
      return []
    }

    // Group by week
    const weekMap = new Map<
      string,
      {
        appStoreSum: number
        appStoreCount: number
        googlePlaySum: number
        googlePlayCount: number
      }
    >()

    for (const result of reviewResults) {
      // Get week start date
      const weekKey = getWeekStart(result.date)
      if (!weekKey) continue

      // Get rating
      const rating = result.metadata.rating as number
      if (typeof rating !== 'number' || rating < 1 || rating > 5) continue

      // Initialize week entry if needed
      if (!weekMap.has(weekKey)) {
        weekMap.set(weekKey, {
          appStoreSum: 0,
          appStoreCount: 0,
          googlePlaySum: 0,
          googlePlayCount: 0,
        })
      }

      const data = weekMap.get(weekKey)!

      // Add to appropriate source
      if (result.source === 'appstore') {
        data.appStoreSum += rating
        data.appStoreCount++
      } else if (result.source === 'googleplay') {
        data.googlePlaySum += rating
        data.googlePlayCount++
      }
    }

    // Convert to trend points
    const trendPoints: RatingTrendPoint[] = []

    for (const [week, data] of weekMap.entries()) {
      trendPoints.push({
        week,
        weekLabel: formatWeekLabel(week),
        appStoreAvg:
          data.appStoreCount > 0
            ? Math.round((data.appStoreSum / data.appStoreCount) * 10) / 10
            : null,
        appStoreCount: data.appStoreCount,
        googlePlayAvg:
          data.googlePlayCount > 0
            ? Math.round((data.googlePlaySum / data.googlePlayCount) * 10) / 10
            : null,
        googlePlayCount: data.googlePlayCount,
      })
    }

    // Sort by week (oldest to newest)
    return trendPoints.sort((a, b) => a.week.localeCompare(b.week))
  })

  /**
   * Check if we have any review data
   */
  const hasReviews = computed(() => {
    return results.value.some((r) => r.source === 'appstore' || r.source === 'googleplay')
  })

  /**
   * Check if we have App Store reviews
   */
  const hasAppStore = computed(() => {
    return results.value.some((r) => r.source === 'appstore')
  })

  /**
   * Check if we have Google Play reviews
   */
  const hasGooglePlay = computed(() => {
    return results.value.some((r) => r.source === 'googleplay')
  })

  /**
   * Check if we are in "review-only" mode (only app store sources)
   */
  const isReviewOnlyMode = computed(() => {
    if (results.value.length === 0) return false
    // Check if ALL results are from review sources
    return results.value.every((r) => r.source === 'appstore' || r.source === 'googleplay')
  })

  return {
    ratingTrends,
    hasReviews,
    hasAppStore,
    hasGooglePlay,
    isReviewOnlyMode,
  }
}
