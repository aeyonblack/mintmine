<script setup lang="ts">
/**
 * TrendsTab - Container for trend visualizations
 * Clean, professional layout with VolumeSignalChart and SentimentTrend
 */
import { ref, computed, onMounted } from 'vue'
import VolumeSignalChart from '@/components/charts/VolumeSignalChart.vue'
import SentimentTrend from '@/components/charts/SentimentTrend.vue'
import { useCanvasFilters, type Sentiment } from '@/stores/canvasFilters'
import {
  generateTrendTimelineData,
  calculateSentimentSummary,
  type TrendDataPoint,
} from '@/mocks/canvasMocks'
import { formatNumber } from '@/composables/useChartConfig'
import { RotateCcw } from 'lucide-vue-next'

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

// Check if trends filters are active
const hasTrendsFilters = computed(() => {
  return filterStore.dateRange !== null || filterStore.sentiments.length > 0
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
    <Transition
      enter-active-class="transition-all duration-300 ease-out"
      leave-active-class="transition-all duration-200 ease-in"
      enter-from-class="opacity-0 translate-y-2"
      leave-to-class="opacity-0 translate-y-2"
    >
      <div
        v-if="hasTrendsFilters"
        class="fixed bottom-6 left-1/2 -translate-x-1/2 z-50"
      >
        <div class="flex items-center gap-3 px-4 py-2.5 rounded-full bg-strata-800/95 backdrop-blur-lg border border-strata-700 shadow-xl shadow-black/20">
          <div class="text-xs text-secondary">
            <span class="text-primary font-medium">{{ formatNumber(summary.total) }}</span>
            results
            <span v-if="filterStore.sentiments.length > 0" class="text-tertiary">
              · {{ filterStore.sentiments.join(', ') }}
            </span>
          </div>
          <button
            @click="resetTrendsFilters"
            class="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-strata-700 hover:bg-strata-600 text-xs text-secondary hover:text-primary transition-all"
          >
            <RotateCcw :size="12" />
            Reset
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>
