<script setup lang="ts">
/**
 * KeywordsTab - Container for keyword-related visualizations
 * Amber accent, creative chart types (bubble, radial, treemap)
 */
import { ref, computed, inject, type Ref } from 'vue'
import KeywordBubbleChart from '@/components/charts/KeywordBubbleChart.vue'
import FeatureRadialChart from '@/components/charts/FeatureRadialChart.vue'
import CanvasFilterPill from '@/components/canvas/CanvasFilterPill.vue'
import { useCanvasFilters } from '@/stores/canvasFilters'
import { useKeywordsAnalytics } from '@/composables/useKeywordsAnalytics'
import { generateFeatureRequests, calculateKeywordTotals, type FeatureRequest } from '@/mocks/keywordsMocks'
import type { NormalizedResult } from '@/types/search'


const filterStore = useCanvasFilters()

// Inject search data from parent
const filteredResults = inject<Ref<NormalizedResult[]>>('filteredResults', ref([]))
const searchQuery = inject<Ref<string>>('searchQuery', ref(''))

// Fetch keywords from API using KeyBERT
const { keywords: keywordsData, loading: keywordsLoading, error: keywordsError } = useKeywordsAnalytics({
  results: filteredResults,
  query: searchQuery,
})

// Feature requests (still using mocks for now - TODO: implement backend)
const featureRequestsData = ref<FeatureRequest[]>(generateFeatureRequests())

// Totals
const totals = computed(() => calculateKeywordTotals(keywordsData.value))

// Handle keyword toggle
function handleKeywordToggled(keywordId: string) {
  filterStore.toggleKeyword(keywordId)
}

// Handle feature toggle
function handleFeatureToggled(featureId: string) {
  filterStore.toggleFeatureCluster(featureId)
}

// Reset keyword filters
function resetKeywordFilters() {
  filterStore.keywords = []
  filterStore.featureClusters = []
}

// Filter count
const filterCount = computed(() => {
  return (
    filterStore.keywords.length +
    filterStore.featureClusters.length
  )
})
</script>

<template>
  <div class="keywords-tab space-y-8">
    <!-- Loading state -->
    <div v-if="keywordsLoading" class="flex items-center justify-center py-12">
      <div class="flex items-center gap-2 text-secondary">
        <div class="w-5 h-5 border-2 border-mint border-t-transparent rounded-full animate-spin"></div>
        <span class="text-sm">Analyzing keywords...</span>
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
      <div class="h-px bg-gradient-to-r from-transparent via-strata-700 to-transparent"></div>

      <!-- Section 2: Feature Requests -->
      <section>
        <FeatureRadialChart
          :data="featureRequestsData"
          :selected-features="filterStore.featureClusters"
          @feature-toggled="handleFeatureToggled"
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
