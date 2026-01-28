<script setup lang="ts">
/**
 * KeywordsTab - Container for keyword-related visualizations
 *
 * Keywords are analyzed ONCE per search in the store (triggered by search results).
 * This tab is a read-only consumer of the cached analysis.
 * When a keyword is selected, only the visual highlight changes - no recomputation.
 */
import { computed, inject, ref, watch, type Ref } from 'vue'
import { storeToRefs } from 'pinia'
import KeywordBubbleChart from '@/components/charts/KeywordBubbleChart.vue'
import KeywordTrendsTimeline from '@/components/charts/KeywordTrendsTimeline.vue'
import CanvasFilterPill from '@/components/canvas/CanvasFilterPill.vue'
import HeartbeatTypewriter from '@/components/ui/HeartbeatTypewriter.vue'
import { useCanvasFilters } from '@/stores/canvasFilters'
import { useKeywordAnalytics } from '@/stores/keywordAnalytics'
import type { TimeRange } from '@/types/search'
import type { KeywordTrendRange } from '@/types/analytics'


const filterStore = useCanvasFilters()
const keywordStore = useKeywordAnalytics()
const {
  keywords: keywordsData,
  loading: keywordsLoading,
  error: keywordsError,
  keywordTrends,
  trendRange,
  trendVisibleKeywords,
  trendShowAllKeywords,
} = storeToRefs(keywordStore)
const { setTrendRange, initTrendUi, setTrendVisibleKeywords, setTrendShowAllKeywords } = keywordStore
const searchTimeRange = inject<Ref<TimeRange>>('searchTimeRange', ref('month' as TimeRange))


const maxRangeDays = computed(() => {
  const mapping: Record<TimeRange, number> = {
    day: 1,
    week: 7,
    month: 30,
    '3months': 90,
    '6months': 180,
    year: 365,
    all: 365,
  }
  return mapping[searchTimeRange.value] ?? 30
})

const trendRangeOptions = computed(() => {
  const options: Array<{ id: KeywordTrendRange; label: string; days?: number }> = [
    { id: 'week', label: 'Past Week', days: 7 },
    { id: '2weeks', label: 'Past 2 Weeks', days: 14 },
    { id: 'month', label: 'Past Month', days: 30 },
    { id: 'max', label: 'Max' },
  ]
  return options.filter((opt) => !opt.days || opt.days <= maxRangeDays.value || opt.id === 'max')
})

watch(trendRangeOptions, (options) => {
  if (!options.find((opt) => opt.id === trendRange.value)) {
    setTrendRange('max')
  }
})

const trendSeries = computed(() => {
  const trendData = keywordTrends.value
  const orderedKeywords = keywordsData.value.map((k) => k.word)
  const keywords = orderedKeywords.filter((word) => trendData[word])
  const fallback = keywords.length > 0 ? keywords : Object.keys(trendData)
  return fallback.map((keyword) => ({
    keyword,
    points: trendData[keyword] ?? [],
  }))
})

const trendSeriesSignature = computed(() => trendSeries.value.map((series) => series.keyword).join('|'))
const maxSelectable = 10

watch(
  trendSeriesSignature,
  (signature) => {
    const available = trendSeries.value.map((series) => series.keyword)
    if (available.length === 0) return
    const defaults = available.slice(0, maxSelectable)
    initTrendUi(signature, available, defaults)
  },
  { immediate: true },
)

// Handle keyword toggle - receives both id and word from chart
function handleKeywordToggled(keywordId: string, keywordWord: string) {
  filterStore.toggleKeyword(keywordId, keywordWord)
}

// Handle feature toggle
// Reset keyword filters
function resetKeywordFilters() {
  filterStore.clearKeywords()
}

// Filter count
const filterCount = computed(() => {
  return filterStore.keywords.length
})
</script>

<template>
  <div class="keywords-tab space-y-8">
    <!-- Loading state -->
    <div v-if="keywordsLoading" class="flex items-center justify-center py-12">
      <div class="text-center">
        <HeartbeatTypewriter />
      </div>
    </div>

    <!-- Error state -->
    <div v-else-if="keywordsError" class="flex items-center justify-center py-12">
      <div class="text-sm text-red-400">
        {{ keywordsError }}
      </div>
    </div>

    <!-- Content -->
    <template v-else>
      <!-- Section 1: Keyword Bubble Chart (full width) -->
      <section>
        <KeywordBubbleChart
          :data="keywordsData"
          :selected-keywords="filterStore.keywords"
          @keyword-toggled="handleKeywordToggled"
        />
      </section>

      <!-- Divider -->
      <div class="h-px bg-gradient-to-r from-transparent via-strata-700 to-transparent my-8"></div>

      <!-- Section 2: Keyword Trends Timeline -->
      <section>
        <KeywordTrendsTimeline
          :series="trendSeries"
          :trend-range="trendRange"
          :range-options="trendRangeOptions"
          :visible-keywords="trendVisibleKeywords"
          :show-all-keywords="trendShowAllKeywords"
          @update:trendRange="setTrendRange"
          @update:visibleKeywords="setTrendVisibleKeywords"
          @update:showAllKeywords="setTrendShowAllKeywords"
        />
      </section>

      <!-- Active filters summary -->
      <CanvasFilterPill
        :filter-count="filterCount"
        color-theme="amber"
        @reset="resetKeywordFilters"
      />
    </template>
  </div>
</template>
