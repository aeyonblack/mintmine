/**
 * Results Filter Composable
 *
 * Provides pure, composable filter functions for search results.
 * Filters are additive - they compose on the currently filtered set.
 *
 * Architecture:
 * - Pure filter functions (easily testable)
 * - Reactive computed for automatic updates
 * - Filters compose via function composition
 */

import { computed, type Ref } from 'vue'
import type { NormalizedResult, Sentiment } from '@/types/search'
import type { DateRange } from '@/stores/canvasFilters'

// ============================================================================
// Pure Filter Functions
// ============================================================================

/**
 * Filter results by date range (inclusive)
 */
export function filterByDateRange(
  results: NormalizedResult[],
  dateRange: DateRange | null
): NormalizedResult[] {
  if (!dateRange) return results

  return results.filter((result) => {
    const resultDate = new Date(result.date)
    return resultDate >= dateRange.start && resultDate <= dateRange.end
  })
}

/**
 * Filter results by sentiment labels
 * If no sentiments selected, return all results (no filter)
 */
export function filterBySentiments(
  results: NormalizedResult[],
  sentiments: Sentiment[]
): NormalizedResult[] {
  if (sentiments.length === 0) return results

  return results.filter((result) => {
    const resultSentiment = (result.metadata.sentiment as Sentiment) || 'neutral'
    return sentiments.includes(resultSentiment)
  })
}

/**
 * Apply all filters in composition (order matters for performance)
 * Filters compose: each filter operates on output of previous filter
 */
export function applyFilters(
  results: NormalizedResult[],
  filters: {
    dateRange: DateRange | null
    sentiments: Sentiment[]
  }
): NormalizedResult[] {
  let filtered = results

  // Apply date range first (typically reduces set significantly)
  filtered = filterByDateRange(filtered, filters.dateRange)

  // Apply sentiment filter to remaining results
  filtered = filterBySentiments(filtered, filters.sentiments)

  return filtered
}

// ============================================================================
// Reactive Composable
// ============================================================================

export interface ResultsFilterOptions {
  results: Ref<NormalizedResult[]>
  dateRange: Ref<DateRange | null>
  sentiments: Ref<Sentiment[]>
}

/**
 * Reactive results filter composable
 *
 * Automatically recomputes filtered results when filters change.
 * Returns both filtered results and metadata about active filters.
 *
 * Usage:
 *   const { filteredResults, activeFilters, hasFilters } = useResultsFilter({
 *     results: searchResults,
 *     dateRange: computed(() => filterStore.dateRange),
 *     sentiments: computed(() => filterStore.sentiments)
 *   })
 */
export function useResultsFilter(options: ResultsFilterOptions) {
  const { results, dateRange, sentiments } = options

  // Reactively compute filtered results
  const filteredResults = computed(() => {
    return applyFilters(results.value, {
      dateRange: dateRange.value,
      sentiments: sentiments.value,
    })
  })

  // Metadata about active filters
  const activeFilters = computed(() => {
    const active: Array<{ type: string; label: string }> = []

    if (dateRange.value) {
      const start = dateRange.value.start.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
      })
      const end = dateRange.value.end.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
      })
      active.push({
        type: 'dateRange',
        label: `${start} - ${end}`,
      })
    }

    if (sentiments.value.length > 0) {
      sentiments.value.forEach((sentiment) => {
        active.push({
          type: 'sentiment',
          label: sentiment.charAt(0).toUpperCase() + sentiment.slice(1),
        })
      })
    }

    return active
  })

  const hasFilters = computed(() => activeFilters.value.length > 0)

  const filterCount = computed(() => {
    let count = 0
    if (dateRange.value) count++
    count += sentiments.value.length
    return count
  })

  return {
    filteredResults,
    activeFilters,
    hasFilters,
    filterCount,
  }
}
