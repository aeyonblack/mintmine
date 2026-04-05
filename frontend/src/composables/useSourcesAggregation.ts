/**
 * Sources Aggregation Composable
 *
 * Transforms search results into source analytics data for visualization.
 * Computes source distribution, store ratings, and engagement histogram.
 */

import { computed, type Ref } from 'vue'
import type { NormalizedResult } from '@/types/search'
import type {
  SourceDistribution,
  CommunityDistribution,
  EngagementBucket,
  RatingDistribution,
} from '@/mocks/sourcesMocks'
import { normalizeSubredditKey } from '@/services/subreddits'

export interface SourcesAggregationOptions {
  results: Ref<NormalizedResult[]>
  selectedSubreddits?: Ref<string[]>
}

/**
 * Aggregate search results into source distribution data
 */
function aggregateSourceDistribution(
  results: NormalizedResult[]
): SourceDistribution[] {
  const sourceMap = new Map<string, { count: number; engagement: number }>()

  // Count results and engagement by source
  for (const result of results) {
    const source = result.source
    // Validate engagement values are numbers
    const upvotes = typeof result.engagement.upvotes === 'number' ? result.engagement.upvotes : 0
    const comments = typeof result.engagement.comments === 'number' ? result.engagement.comments : 0
    const engagement = upvotes + comments

    if (!sourceMap.has(source)) {
      sourceMap.set(source, { count: 0, engagement: 0 })
    }

    const data = sourceMap.get(source)!
    data.count++
    data.engagement += engagement
  }

  const sourceColors: Record<string, string> = {
    reddit: '#FF4500',
    hackernews: '#FF6600',
    producthunt: '#DA552F',
    appstore: '#0D96F6',
    googleplay: '#34A853',
  }

  // Convert to SourceDistribution format
  const total = results.length
  const distributions: SourceDistribution[] = []

  sourceMap.forEach((data, sourceId) => {
    distributions.push({
      id: sourceId,
      name: sourceId.charAt(0).toUpperCase() + sourceId.slice(1),
      count: data.count,
      percentage: total > 0 ? Math.round((data.count / total) * 100) : 0,
      avgEngagement: Math.round(data.engagement / data.count), // Average engagement
      color: sourceColors[sourceId] ?? '#6b7280',
    })
  })

  // Sort by count descending
  return distributions.sort((a, b) => b.count - a.count)
}

/**
 * Aggregate filtered Reddit results into selected-community distribution data.
 * Includes every search-selected subreddit so empty communities stay visible.
 */
function aggregateCommunityDistribution(
  results: NormalizedResult[],
  selectedSubreddits: string[]
): CommunityDistribution[] {
  const order = new Map<string, number>()
  const communities = selectedSubreddits
    .map((value) => normalizeSubredditKey(value))
    .filter((value, index, array) => {
      if (!value) return false
      if (array.indexOf(value) !== index) return false
      order.set(value, index)
      return true
    })

  if (communities.length === 0) return []

  const communityMap = new Map<string, { count: number; engagement: number }>()

  for (const community of communities) {
    communityMap.set(community, { count: 0, engagement: 0 })
  }

  for (const result of results) {
    if (result.source !== 'reddit') continue

    const rawSubreddit = result.metadata.subreddit
    if (typeof rawSubreddit !== 'string') continue

    const key = normalizeSubredditKey(rawSubreddit)
    const existing = communityMap.get(key)
    if (!existing) continue

    const upvotes = typeof result.engagement.upvotes === 'number' ? result.engagement.upvotes : 0
    const comments = typeof result.engagement.comments === 'number' ? result.engagement.comments : 0

    existing.count += 1
    existing.engagement += upvotes + comments
  }

  const total = Array.from(communityMap.values()).reduce((sum, item) => sum + item.count, 0)

  return Array.from(communityMap.entries())
    .map(([community, data]) => ({
      id: community,
      name: community,
      count: data.count,
      percentage: total > 0 ? Math.round((data.count / total) * 100) : 0,
      avgEngagement: data.count > 0 ? Math.round(data.engagement / data.count) : 0,
      color: '#C084FC',
    }))
    .sort((a, b) => {
      if (b.count !== a.count) return b.count - a.count
      return (order.get(a.id) ?? 0) - (order.get(b.id) ?? 0)
    })
}

/**
 * Aggregate search results into engagement histogram buckets
 */
function aggregateEngagementHistogram(
  results: NormalizedResult[]
): EngagementBucket[] {
  // Define engagement buckets with realistic ranges
  // All engagement calculations: upvotes + comments
  const bucketRanges = [
    { min: 0, max: 5, isOpenEnded: false },
    { min: 6, max: 10, isOpenEnded: false },
    { min: 11, max: 25, isOpenEnded: false },
    { min: 26, max: 50, isOpenEnded: false },
    { min: 51, max: 100, isOpenEnded: false },
    { min: 101, max: 999999, isOpenEnded: true }, // "101+" bucket captures everything above
  ]

  const buckets = bucketRanges
    .map((range) => {
      const count = results.filter((result) => {
        // Validate engagement values are numbers
        const upvotes = typeof result.engagement.upvotes === 'number' ? result.engagement.upvotes : 0
        const comments = typeof result.engagement.comments === 'number' ? result.engagement.comments : 0
        const engagement = Math.max(0, upvotes + comments) // Ensure non-negative
        return engagement >= range.min && engagement <= range.max
      }).length

      // Display label: "0-5" or "101+"
      const displayLabel = range.isOpenEnded ? `${range.min}+` : `${range.min}-${range.max}`

      return {
        range: displayLabel,
        count,
        minValue: range.min,
        maxValue: range.max, // Use realistic max (999999) not Infinity
      }
    })

  // Always return all buckets, even if empty (they'll be shown dimmed in the chart)
  // This ensures bars don't disappear when filters are applied - they just dim
  // Empty buckets are visual feedback that no results fall in that engagement range
  return buckets
}

/**
 * Aggregate App Store ratings from results
 */
function aggregateAppStoreRatings(
  results: NormalizedResult[]
): RatingDistribution[] {
  const appStoreResults = results.filter((r) => r.source === 'appstore')
  const ratingMap = new Map<number, number>()

  for (const result of appStoreResults) {
    const rating = result.metadata.rating as unknown
    // Validate rating is a number
    if (typeof rating === 'number' && rating > 0) {
      const rounded = Math.round(Math.max(1, Math.min(5, rating))) // Clamp to 1-5
      ratingMap.set(rounded, (ratingMap.get(rounded) || 0) + 1)
    }
  }

  // Ensure all ratings 1-5 are represented
  const total = appStoreResults.length
  const ratings: RatingDistribution[] = []

  for (let i = 5; i >= 1; i--) {
    const count = ratingMap.get(i) || 0
    ratings.push({
      rating: i,
      count,
      percentage: total > 0 ? Math.round((count / total) * 100) : 0,
    })
  }

  return ratings
}

/**
 * Aggregate Google Play ratings from results
 */
function aggregateGooglePlayRatings(
  results: NormalizedResult[]
): RatingDistribution[] {
  const googlePlayResults = results.filter((r) => r.source === 'googleplay')
  const ratingMap = new Map<number, number>()

  for (const result of googlePlayResults) {
    const rating = result.metadata.rating as unknown
    // Validate rating is a number
    if (typeof rating === 'number' && rating > 0) {
      const rounded = Math.round(Math.max(1, Math.min(5, rating))) // Clamp to 1-5
      ratingMap.set(rounded, (ratingMap.get(rounded) || 0) + 1)
    }
  }

  // Ensure all ratings 1-5 are represented
  const total = googlePlayResults.length
  const ratings: RatingDistribution[] = []

  for (let i = 5; i >= 1; i--) {
    const count = ratingMap.get(i) || 0
    ratings.push({
      rating: i,
      count,
      percentage: total > 0 ? Math.round((count / total) * 100) : 0,
    })
  }

  return ratings
}

/**
 * Reactive sources aggregation composable
 *
 * Automatically recomputes source analytics when results change.
 *
 * Usage:
 *   const { sourceDistribution, engagementHistogram, appStoreRatings, googlePlayRatings } = useSourcesAggregation({
 *     results: searchResults
 *   })
 */
export function useSourcesAggregation(options: SourcesAggregationOptions) {
  const {
    results,
    selectedSubreddits = computed(() => []),
  } = options

  const sourceDistribution = computed(() =>
    aggregateSourceDistribution(results.value)
  )

  const communityDistribution = computed(() =>
    aggregateCommunityDistribution(results.value, selectedSubreddits.value)
  )

  const engagementHistogram = computed(() =>
    aggregateEngagementHistogram(results.value)
  )

  const appStoreRatings = computed(() =>
    aggregateAppStoreRatings(results.value)
  )

  const googlePlayRatings = computed(() =>
    aggregateGooglePlayRatings(results.value)
  )

  return {
    sourceDistribution,
    communityDistribution,
    engagementHistogram,
    appStoreRatings,
    googlePlayRatings,
  }
}
