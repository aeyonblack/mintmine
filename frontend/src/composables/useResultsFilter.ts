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
import { normalizeSubredditKey } from '@/services/subreddits'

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
 * Filter results by source
 * If no sources selected, return all results (no filter)
 */
export function filterBySources(
  results: NormalizedResult[],
  sources: string[]
): NormalizedResult[] {
  if (sources.length === 0) return results

  return results.filter((result) => sources.includes(result.source))
}

/**
 * Filter Reddit results by subreddit while leaving other sources intact.
 * If no subreddit filters are selected, return all results (no filter).
 */
export function filterBySubreddits(
  results: NormalizedResult[],
  subreddits: string[]
): NormalizedResult[] {
  if (subreddits.length === 0) return results

  const selected = new Set(
    subreddits
      .map((value) => normalizeSubredditKey(value))
      .filter(Boolean)
  )

  if (selected.size === 0) return results

  return results.filter((result) => {
    if (result.source !== 'reddit') return true

    const rawSubreddit = result.metadata.subreddit
    if (typeof rawSubreddit !== 'string') return false

    return selected.has(normalizeSubredditKey(rawSubreddit))
  })
}

/**
 * Filter results by store rating (App Store)
 * If no ratings selected, return all results (no filter)
 * Ratings are 1-5 stars
 */
export function filterByAppStoreRatings(
  results: NormalizedResult[],
  ratings: number[]
): NormalizedResult[] {
  if (ratings.length === 0) return results

  return results.filter((result) => {
    if (result.source !== 'appstore') return true
    const rating = result.metadata.rating as number | undefined
    return rating && ratings.includes(Math.round(rating))
  })
}

/**
 * Filter results by store rating (Google Play)
 * If no ratings selected, return all results (no filter)
 * Ratings are 1-5 stars
 */
export function filterByGooglePlayRatings(
  results: NormalizedResult[],
  ratings: number[]
): NormalizedResult[] {
  if (ratings.length === 0) return results

  return results.filter((result) => {
    if (result.source !== 'googleplay') return true
    const rating = result.metadata.rating as number | undefined
    return rating && ratings.includes(Math.round(rating))
  })
}

/**
 * Filter results by engagement range
 * If no range selected, return all results (no filter)
 * Engagement = upvotes + comments
 */
export function filterByEngagementRange(
  results: NormalizedResult[],
  range: { min: number; max: number } | null
): NormalizedResult[] {
  if (!range) return results

  return results.filter((result) => {
    const engagement = result.engagement.upvotes + result.engagement.comments
    return engagement >= range.min && engagement <= range.max
  })
}

/**
 * Filter results by keyword words
 * If no keywords selected, return all results (no filter)
 * Searches in title and content (case-insensitive)
 */
export function filterByKeywords(
  results: NormalizedResult[],
  keywordWords: string[]
): NormalizedResult[] {
  if (keywordWords.length === 0) return results

  return results.filter((result) => {
    const searchText = `${result.title} ${result.content}`.toLowerCase()
    // Result must contain at least one selected keyword
    return keywordWords.some((keyword) =>
      searchText.includes(keyword.toLowerCase())
    )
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
    sources: string[]
    subreddits: string[]
    appStoreRatings: number[]
    googlePlayRatings: number[]
    engagementRange: { min: number; max: number } | null
    keywordWords?: string[]
  }
): NormalizedResult[] {
  let filtered = results

  // Apply date range first (typically reduces set significantly)
  filtered = filterByDateRange(filtered, filters.dateRange)

  // Apply sentiment filter
  filtered = filterBySentiments(filtered, filters.sentiments)

  // Apply source filter
  filtered = filterBySources(filtered, filters.sources)

  // Apply subreddit filter (Reddit-only)
  filtered = filterBySubreddits(filtered, filters.subreddits)

  // Apply store rating filters
  filtered = filterByAppStoreRatings(filtered, filters.appStoreRatings)
  filtered = filterByGooglePlayRatings(filtered, filters.googlePlayRatings)

  // Apply engagement range filter
  filtered = filterByEngagementRange(filtered, filters.engagementRange)

  // Apply keyword filter
  if (filters.keywordWords) {
    filtered = filterByKeywords(filtered, filters.keywordWords)
  }

  return filtered
}

// ============================================================================
// Reactive Composable
// ============================================================================

export interface ResultsFilterOptions {
  results: Ref<NormalizedResult[]>
  dateRange: Ref<DateRange | null>
  sentiments: Ref<Sentiment[]>
  sources?: Ref<string[]>
  subreddits?: Ref<string[]>
  appStoreRatings?: Ref<number[]>
  googlePlayRatings?: Ref<number[]>
  engagementRange?: Ref<{ min: number; max: number } | null>
  keywordWords?: Ref<string[]>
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
  const {
    results,
    dateRange,
    sentiments,
    sources = computed(() => []),
    subreddits = computed(() => []),
    appStoreRatings = computed(() => []),
    googlePlayRatings = computed(() => []),
    engagementRange = computed(() => null),
    keywordWords = computed(() => []),
  } = options

  // Reactively compute filtered results
  const filteredResults = computed(() => {
    return applyFilters(results.value, {
      dateRange: dateRange.value,
      sentiments: sentiments.value,
      sources: sources.value,
      subreddits: subreddits.value,
      appStoreRatings: appStoreRatings.value,
      googlePlayRatings: googlePlayRatings.value,
      engagementRange: engagementRange.value,
      keywordWords: keywordWords.value,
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

    if (sources.value.length > 0) {
      sources.value.forEach((source) => {
        const sourceLabel = source.charAt(0).toUpperCase() + source.slice(1)
        active.push({
          type: 'source',
          label: sourceLabel,
        })
      })
    }

    if (subreddits.value.length > 0) {
      subreddits.value.forEach((subreddit) => {
        const normalized = normalizeSubredditKey(subreddit)
        if (!normalized) return
        active.push({
          type: 'subreddit',
          label: `r/${normalized}`,
        })
      })
    }

    if (appStoreRatings.value.length > 0) {
      appStoreRatings.value.forEach((rating) => {
        active.push({
          type: 'appstoreRating',
          label: `App Store ${rating}★`,
        })
      })
    }

    if (googlePlayRatings.value.length > 0) {
      googlePlayRatings.value.forEach((rating) => {
        active.push({
          type: 'googleplayRating',
          label: `Play ${rating}★`,
        })
      })
    }

    if (engagementRange.value) {
      const { min, max } = engagementRange.value
      // Show as "101+" if max is very large (like 999999), otherwise show range
      const label = max >= 100000 
        ? `${min}+ engagement`
        : `${min}-${max} engagement`
      active.push({
        type: 'engagement',
        label,
      })
    }

    if (keywordWords.value.length > 0) {
      keywordWords.value.forEach((keyword) => {
        active.push({
          type: 'keyword',
          label: keyword,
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
    count += sources.value.length
    count += subreddits.value.length
    count += appStoreRatings.value.length
    count += googlePlayRatings.value.length
    if (engagementRange.value) count++
    count += keywordWords.value.length
    return count
  })

  return {
    filteredResults,
    activeFilters,
    hasFilters,
    filterCount,
  }
}
