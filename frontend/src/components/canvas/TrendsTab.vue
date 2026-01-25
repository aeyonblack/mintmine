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

// Inject search results from parent (SearchView)
const searchResults = inject<Ref<NormalizedResult[]>>('searchResults', ref([]))

// Aggregate search results into trend data
const { trendData, filteredTrendData } = useTrendsAggregation({
  results: searchResults,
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
</script>

<template>
  <div class="trends-tab">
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
