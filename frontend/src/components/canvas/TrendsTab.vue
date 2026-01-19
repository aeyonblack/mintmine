<script setup lang="ts">
/**
 * TrendsTab - Container for trend visualizations
 * Clean, professional layout with VolumeSignalChart and SentimentTrend
 */
import { ref, computed, onMounted } from 'vue'
import VolumeSignalChart from '@/components/charts/VolumeSignalChart.vue'
import SentimentTrend from '@/components/charts/SentimentTrend.vue'
import CanvasFilterPill from '@/components/canvas/CanvasFilterPill.vue'
import { useCanvasFilters, type Sentiment } from '@/stores/canvasFilters'
import {
  generateTrendTimelineData,
  calculateSentimentSummary,
  type TrendDataPoint,
} from '@/mocks/canvasMocks'
import { formatNumber } from '@/composables/useChartConfig'

const filterStore = useCanvasFilters()

// Chart data
const trendData = ref<TrendDataPoint[]>([])

// Computed filtered data based on active filters
const filteredTrendData = computed(() => {
  let data = trendData.value

  // Filter by date range if set
  if (filterStore.dateRange) {
    data = data.filter((point) => {
      const date = new Date(point.date)
      return date >= filterStore.dateRange!.start && date <= filterStore.dateRange!.end
    })
  }

  return data
})

// Summary stats
const summary = computed(() => calculateSentimentSummary(filteredTrendData.value))

// Initialize data
onMounted(() => {
  trendData.value = generateTrendTimelineData()
})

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
