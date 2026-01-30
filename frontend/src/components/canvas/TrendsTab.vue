<script setup lang="ts">
/**
 * TrendsTab - Container for trend visualizations
 * Clean, professional layout with VolumeSignalChart and SentimentTrend
 */
import { ref, computed, inject, type Ref } from 'vue'
import VolumeSignalChart from '@/components/charts/VolumeSignalChart.vue'
import SentimentTrend from '@/components/charts/SentimentTrend.vue'
import CanvasFilterPill from '@/components/canvas/CanvasFilterPill.vue'
import { useCanvasFilters, type Sentiment } from '@/stores/canvasFilters'
import { useTrendsAggregation } from '@/composables/useTrendsAggregation'
import { calculateSentimentSummary } from '@/mocks/canvasMocks'
import type { NormalizedResult } from '@/types/search'

const filterStore = useCanvasFilters()

// Inject trend results from parent (SearchView)
// These results are filtered by sentiment/source/engagement but NOT by date range
// This ensures the timeline always shows the full date range and handles don't reset
const trendResults = inject<Ref<NormalizedResult[]>>('trendResults', ref([]))
const totalResults = inject<Ref<number>>('totalResults', ref(0))

// Also inject regular filtered results for other purposes
const filteredResults = inject<Ref<NormalizedResult[]>>('filteredResults', ref([]))

// Aggregate trend results into trend data
// The trendResults already have all dates (no date filtering yet)
// The aggregation will show all dates, and date/sentiment filters are visual only
const { trendData, filteredTrendData } = useTrendsAggregation({
  results: trendResults,
  dateRange: computed(() => filterStore.dateRange),
  sentiments: computed(() => filterStore.sentiments),
})

// Summary stats
const summary = computed(() => calculateSentimentSummary(filteredTrendData.value))

// Handle date range selection from VolumeSignalChart
function handleRangeSelected(range: { start: Date; end: Date } | null) {
  filterStore.setDateRange(range)
}

// Handle sentiment toggle from SentimentTrend
function handleSentimentToggled(sentiment: Sentiment) {
  filterStore.toggleSentiment(sentiment)
}

// Filter count for trends
const trendsFilterCount = computed(() => {
  let count = 0
  if (filterStore.dateRange) count++
  count += filterStore.sentiments.length
  return count
})

// Reset trends filters
function resetTrendsFilters() {
  filterStore.resetTrends()
}

// Results summary for display
// Shows the effect of source/sentiment/engagement filters (but not date range)
// Date range is applied visually in the timeline
const resultsSummary = computed(() => {
  const filtered = trendResults.value.length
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
  <div class="trends-tab">
    <!-- Results Summary (shown when filters from other tabs are active) -->
    <div
      v-if="resultsSummary"
      class="px-1 py-2 bg-strata-900/30 border border-strata-700 rounded text-[11px] text-tertiary mb-4"
    >
      Showing
      <span class="font-semibold text-secondary">{{
        resultsSummary.filtered.toLocaleString()
      }}</span>
      of
      <span class="font-semibold text-secondary">{{ resultsSummary.total.toLocaleString() }}</span>
      results
      <span class="text-muted">({{ resultsSummary.percentage }}%)</span>
    </div>

    <!-- Section: Volume & Signal -->
    <section class="mb-10">
      <VolumeSignalChart
        :data="trendData"
        :selected-range="filterStore.dateRange"
        @range-selected="handleRangeSelected"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700 to-transparent mb-10"></div>

    <!-- Section: Sentiment -->
    <section>
      <SentimentTrend
        :data="filteredTrendData"
        :selected-sentiments="filterStore.sentiments"
        @sentiment-toggled="handleSentimentToggled"
      />
    </section>

    <!-- Active filters summary -->
    <CanvasFilterPill
      :filter-count="trendsFilterCount"
      color-theme="neutral"
      @reset="resetTrendsFilters"
    />
  </div>
</template>
