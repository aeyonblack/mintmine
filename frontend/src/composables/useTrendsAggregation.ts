/**
 * Trends Aggregation Composable
 *
 * Transforms search results into time-series trend data for visualization.
 * Groups results by date, counts sentiment distribution, and averages signal strength.
 */

import { computed, type Ref } from 'vue'
import type { NormalizedResult, Sentiment } from '@/types/search'
import type { TrendDataPoint } from '@/mocks/canvasMocks'

export interface DateRange {
  start: Date
  end: Date
}

export interface TrendsAggregationOptions {
  results: Ref<NormalizedResult[]>
  dateRange: Ref<DateRange | null>
  sentiments: Ref<Sentiment[]>
}

/**
 * Aggregates search results into trend data points grouped by date.
 *
 * @param options - Configuration options
 * @returns Aggregated and filtered trend data
 */
export function useTrendsAggregation(options: TrendsAggregationOptions) {
  const { results, dateRange, sentiments } = options

  /**
   * Base trend data aggregated by date (YYYY-MM-DD)
   */
  const trendData = computed<TrendDataPoint[]>(() => {
    if (!results.value || results.value.length === 0) {
      return []
    }

    // Group results by date
    const groupedByDate = new Map<string, NormalizedResult[]>()

    for (const result of results.value) {
      // Extract date portion (YYYY-MM-DD) from ISO datetime
      const dateKey = result.date.split('T')[0]
      if (!dateKey) continue

      if (!groupedByDate.has(dateKey)) {
        groupedByDate.set(dateKey, [])
      }
      groupedByDate.get(dateKey)!.push(result)
    }

    // Aggregate each date group into a TrendDataPoint
    const dataPoints: TrendDataPoint[] = []

    for (const [dateKey, dayResults] of groupedByDate.entries()) {
      // Count sentiment distribution
      let positiveCount = 0
      let neutralCount = 0
      let negativeCount = 0

      // Collect signal strengths for averaging
      const signalScores: number[] = []

      for (const result of dayResults) {
        // Get sentiment (default to neutral if not present)
        const sentiment = (result.metadata.sentiment as Sentiment) || 'neutral'

        if (sentiment === 'positive') {
          positiveCount++
        } else if (sentiment === 'negative') {
          negativeCount++
        } else {
          neutralCount++
        }

        // Collect signal strength if available
        if (result.engagement.score !== undefined) {
          signalScores.push(result.engagement.score)
        }
      }

      // Calculate average signal strength
      const avgSignal =
        signalScores.length > 0
          ? signalScores.reduce((sum, score) => sum + score, 0) / signalScores.length
          : 50 // Default to middle score if no scores available

      dataPoints.push({
        date: dateKey,
        count: dayResults.length,
        signalStrength: Math.round(avgSignal),
        positive: positiveCount,
        neutral: neutralCount,
        negative: negativeCount,
      })
    }

    // Sort by date (oldest to newest for time-series)
    return dataPoints.sort((a, b) => a.date.localeCompare(b.date))
  })

  /**
   * Trend data filtered by date range and sentiment selection
   */
  const filteredTrendData = computed<TrendDataPoint[]>(() => {
    let data = trendData.value

    // Apply date range filter
    if (dateRange.value) {
      data = data.filter((point) => {
        const date = new Date(point.date)
        return date >= dateRange.value!.start && date <= dateRange.value!.end
      })
    }

    // Apply sentiment filter
    // If specific sentiments are selected, zero out unselected sentiments
    if (sentiments.value.length > 0) {
      data = data.map((point) => {
        const filtered: TrendDataPoint = {
          ...point,
          positive: sentiments.value.includes('positive') ? point.positive : 0,
          neutral: sentiments.value.includes('neutral') ? point.neutral : 0,
          negative: sentiments.value.includes('negative') ? point.negative : 0,
        }
        // Recalculate total count based on filtered sentiments
        filtered.count = filtered.positive + filtered.neutral + filtered.negative
        return filtered
      })
    }

    return data
  })

  return {
    trendData,
    filteredTrendData,
  }
}
