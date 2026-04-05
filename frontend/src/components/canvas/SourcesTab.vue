<script setup lang="ts">
/**
 * SourcesTab - Container for source-related visualizations
 * Bold, minimal layout with uniform purple styling
 * Layout: Source Distribution (full) | App Store + Google Play (side by side) | Engagement (full)
 *
 * Two-level filtering:
 * 1. searchSources - Sources enabled in the search dropdown (if not included, source is completely disabled)
 * 2. filterStore.sources - Interactive canvas filter (if not selected, source is just dimmed)
 */
import { ref, computed, inject, type Ref } from 'vue'
import SourceDistributionChart from '@/components/charts/SourceDistributionChart.vue'
import CommunityDistributionChart from '@/components/charts/CommunityDistributionChart.vue'
import EngagementHistogram from '@/components/charts/EngagementHistogram.vue'
import StoreRatingChart from '@/components/charts/StoreRatingChart.vue'
import RatingTrendChart from '@/components/charts/RatingTrendChart.vue'
import CanvasFilterPill from '@/components/canvas/CanvasFilterPill.vue'
import { useCanvasFilters } from '@/stores/canvasFilters'
import { useSourcesAggregation } from '@/composables/useSourcesAggregation'
import { useReviewAggregation } from '@/composables/useReviewAggregation'
import type { NormalizedResult } from '@/types/search'
import { calculateSourceTotals } from '@/mocks/sourcesMocks'
import { normalizeSubredditKey } from '@/services/subreddits'

const props = defineProps<{
  searchSources?: string[] // Sources enabled in the search dropdown
  searchSubreddits?: string[] // Subreddits selected in the search dropdown
}>()

const filterStore = useCanvasFilters()

// Inject filtered results from parent (after all canvas filters applied)
// Falls back to unfiltered searchResults if not provided
const filteredResults = inject<Ref<NormalizedResult[]>>('filteredResults', ref([]))
const totalResults = inject<Ref<number>>('totalResults', ref(0))

// Aggregate from filtered results so all filters compose reactively
// When user sets date/sentiment in Trends tab, Sources tab automatically updates
const {
  sourceDistribution: rawSourceDistribution,
  communityDistribution,
  engagementHistogram,
  appStoreRatings,
  googlePlayRatings,
} = useSourcesAggregation({
  results: filteredResults,
  selectedSubreddits: computed(() => props.searchSubreddits ?? []),
})

// Review aggregation for rating trends
const { ratingTrends, hasReviews, hasAppStore, hasGooglePlay, isReviewOnlyMode } =
  useReviewAggregation({
    results: filteredResults,
  })

// Ensure all possible sources are always in the distribution, even if 0 count
// This prevents bars from disappearing when filters are applied - they just dim instead
const sourceDistribution = computed(() => {
  const allSourceIds = ['reddit', 'hackernews', 'producthunt', 'appstore', 'googleplay']
  const sourceNames: Record<string, string> = {
    reddit: 'Reddit',
    hackernews: 'Hacker News',
    producthunt: 'Product Hunt',
    appstore: 'App Store',
    googleplay: 'Google Play',
  }

  const existing = new Map(rawSourceDistribution.value.map((s) => [s.id, s]))

  return allSourceIds.map((id) => {
    const existing_entry = existing.get(id)
    if (existing_entry) return existing_entry

    const colors: Record<string, string> = {
      reddit: '#FF4500',
      hackernews: '#FF6600',
      producthunt: '#DA552F',
      appstore: '#0D96F6',
      googleplay: '#34A853',
    }

    // Return 0-count entry for missing source
    return {
      id,
      name: sourceNames[id] ?? id,
      count: 0,
      percentage: 0,
      avgEngagement: 0,
      color: colors[id] ?? '#6b7280',
    }
  })
})

// Check if source is included in search (completely disabled if not)
function isSourceInSearch(sourceId: string): boolean {
  if (!props.searchSources || props.searchSources.length === 0) {
    return true // If no searchSources provided, all sources are enabled
  }
  return props.searchSources.includes(sourceId)
}

// Filter source data to only show sources that are in the search
const filteredSourceData = computed(() => {
  return sourceDistribution.value.map((source) => ({
    ...source,
    // Zero out count if not in search
    count: isSourceInSearch(source.id) ? source.count : 0,
    percentage: isSourceInSearch(source.id) ? source.percentage : 0,
  }))
})

// Disabled sources (not in search)
const disabledSources = computed(() => {
  if (!props.searchSources || props.searchSources.length === 0) {
    return []
  }
  const allSourceIds = ['reddit', 'hackernews', 'producthunt', 'appstore', 'googleplay']
  return allSourceIds.filter((id) => !props.searchSources!.includes(id))
})

// Totals (only count enabled sources)
const totals = computed(() =>
  calculateSourceTotals(sourceDistribution.value.filter((s) => isSourceInSearch(s.id))),
)

// Check if App Store or Google Play is in search sources
const isAppStoreInSearch = computed(() => isSourceInSearch('appstore'))
const isGooglePlayInSearch = computed(() => isSourceInSearch('googleplay'))
const isRedditInSearch = computed(() => isSourceInSearch('reddit'))

// Check if App Store or Google Play is selected in canvas filter (interactive filter)
const isAppStoreSourceFiltered = computed(() => {
  return filterStore.sources.length === 0 || filterStore.sources.includes('appstore')
})

const isGooglePlaySourceFiltered = computed(() => {
  return filterStore.sources.length === 0 || filterStore.sources.includes('googleplay')
})

const isRedditSourceFiltered = computed(() => {
  return filterStore.sources.length === 0 || filterStore.sources.includes('reddit')
})

// Combined: is source fully active (in search AND not filtered out)
const isAppStoreActive = computed(() => isAppStoreInSearch.value && isAppStoreSourceFiltered.value)
const isGooglePlayActive = computed(
  () => isGooglePlayInSearch.value && isGooglePlaySourceFiltered.value,
)
const isCommunityChartActive = computed(
  () => isRedditInSearch.value && isRedditSourceFiltered.value,
)
const hasCommunityScope = computed(() => {
  return (props.searchSubreddits ?? [])
    .map((value) => normalizeSubredditKey(value))
    .filter(Boolean).length > 0
})

// Disable reason for rating charts
const appStoreDisableReason = computed(() => {
  if (!isAppStoreInSearch.value) return 'not-in-search'
  if (!isAppStoreSourceFiltered.value) return 'filtered-out'
  return null
})

const googlePlayDisableReason = computed(() => {
  if (!isGooglePlayInSearch.value) return 'not-in-search'
  if (!isGooglePlaySourceFiltered.value) return 'filtered-out'
  return null
})

const redditDisableReason = computed(() => {
  if (!isRedditInSearch.value) return 'not-in-search'
  if (!isRedditSourceFiltered.value) return 'filtered-out'
  return null
})

// Handle source toggle - only allow if source is in search
function handleSourceToggled(sourceId: string) {
  if (!isSourceInSearch(sourceId)) return

  filterStore.toggleSource(sourceId)

  // Clear rating filters if source is deselected
  if (!filterStore.sources.includes(sourceId)) {
    if (sourceId === 'reddit') {
      filterStore.subreddits = []
    } else if (sourceId === 'appstore') {
      filterStore.appStoreRatings = []
    } else if (sourceId === 'googleplay') {
      filterStore.googlePlayRatings = []
    }
  }
}

function handleSubredditToggled(subreddit: string) {
  if (!isCommunityChartActive.value) return

  filterStore.toggleSubreddit(subreddit)
}

// Handle engagement range selection
function handleEngagementRangeSelected(range: { min: number; max: number } | null) {
  if (range) {
    filterStore.setCommentRange([range.min, range.max])
  } else {
    filterStore.setCommentRange(null)
  }
}

// Handle App Store rating toggle
function handleAppStoreRatingToggled(rating: number) {
  if (isAppStoreActive.value) {
    filterStore.toggleAppStoreRating(rating)
  }
}

// Handle Google Play rating toggle
function handleGooglePlayRatingToggled(rating: number) {
  if (isGooglePlayActive.value) {
    filterStore.toggleGooglePlayRating(rating)
  }
}

// Reset sources filters
function resetSourcesFilters() {
  filterStore.sources = []
  filterStore.subreddits = []
  filterStore.appStoreRatings = []
  filterStore.googlePlayRatings = []
  filterStore.setCommentRange(null)
}

// Convert commentRange [min, max] to { min, max } format for EngagementHistogram
const selectedEngagementRange = computed(() => {
  if (!filterStore.commentRange) return null
  return { min: filterStore.commentRange[0], max: filterStore.commentRange[1] }
})

// Filter count
const filterCount = computed(() => {
  let count = filterStore.sources.length
  count += filterStore.subreddits.length
  count += filterStore.appStoreRatings.length
  count += filterStore.googlePlayRatings.length
  if (filterStore.commentRange) count++
  return count
})

// Results summary for display
const resultsSummary = computed(() => {
  const filtered = filteredResults.value.length
  const total = totalResults.value
  if (filtered === 0 || total === 0) return null
  if (filtered === total) return null // Don't show if not filtered
  return {
    filtered,
    total,
    percentage: Math.round((filtered / total) * 100),
  }
})
</script>

<template>
  <div class="sources-tab space-y-8">
    <!-- Section 1: Source Distribution (full width) -->
    <section>
      <SourceDistributionChart
        :data="filteredSourceData"
        :selected-sources="filterStore.sources"
        :disabled-sources="disabledSources"
        @source-toggled="handleSourceToggled"
      />
    </section>

    <section v-if="hasCommunityScope">
      <CommunityDistributionChart
        :data="communityDistribution"
        :active-subreddits="filterStore.subreddits"
        :disabled="!isCommunityChartActive"
        :disable-reason="redditDisableReason"
        @subreddit-toggled="handleSubredditToggled"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700/50 to-transparent"></div>

    <!-- Section 2: App Store + Google Play side by side -->
    <section class="grid grid-cols-1 md:grid-cols-2 gap-8">
      <StoreRatingChart
        :data="appStoreRatings"
        store="appstore"
        :selected-ratings="filterStore.appStoreRatings"
        :disabled="!isAppStoreActive"
        :disable-reason="appStoreDisableReason"
        @rating-toggled="handleAppStoreRatingToggled"
      />
      <StoreRatingChart
        :data="googlePlayRatings"
        store="googleplay"
        :selected-ratings="filterStore.googlePlayRatings"
        :disabled="!isGooglePlayActive"
        :disable-reason="googlePlayDisableReason"
        @rating-toggled="handleGooglePlayRatingToggled"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700/50 to-transparent"></div>

    <!-- Section 3: Rating Trends (shown in review mode) or Engagement Distribution -->
    <section>
      <!-- Rating Trend Chart for review-only mode -->
      <RatingTrendChart
        v-if="hasReviews"
        :data="ratingTrends"
        :has-app-store="hasAppStore"
        :has-google-play="hasGooglePlay"
      />

      <!-- Engagement Histogram for discussion mode -->
      <EngagementHistogram
        v-else
        :data="engagementHistogram"
        :selected-range="selectedEngagementRange"
        @range-selected="handleEngagementRangeSelected"
      />
    </section>

    <!-- Active filters summary -->
    <CanvasFilterPill
      :filter-count="filterCount"
      color-theme="purple"
      @reset="resetSourcesFilters"
    />
  </div>
</template>
