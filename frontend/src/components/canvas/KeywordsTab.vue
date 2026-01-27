<script setup lang="ts">
/**
 * KeywordsTab - Container for keyword-related visualizations
 *
 * Keywords are extracted ONCE per search from the ORIGINAL (unfiltered) results.
 * The keyword map shows distribution for the entire search, not filtered results.
 * When a keyword is selected, only the visual highlight changes - no recomputation.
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

// Inject ORIGINAL unfiltered search results (not affected by canvas filters)
// Keywords should represent the entire search, not a filtered subset
const keywordSourceResults = inject<Ref<NormalizedResult[]>>('keywordSourceResults', ref([]))
const searchQuery = inject<Ref<string>>('searchQuery', ref(''))
const searchCompletionId = inject<Ref<number>>('searchCompletionId', ref(0))

// Fetch keywords from API using KeyBERT - ONCE per search
const { keywords: keywordsData, loading: keywordsLoading, error: keywordsError } = useKeywordsAnalytics({
  results: keywordSourceResults,
  query: searchQuery,
  searchCompletionId: searchCompletionId,
})

// Feature requests (still using mocks for now - TODO: implement backend)
const featureRequestsData = ref<FeatureRequest[]>(generateFeatureRequests())

// Totals
const totals = computed(() => calculateKeywordTotals(keywordsData.value))

// Handle keyword toggle - receives both id and word from chart
function handleKeywordToggled(keywordId: string, keywordWord: string) {
  filterStore.toggleKeyword(keywordId, keywordWord)
}

// Handle feature toggle
function handleFeatureToggled(featureId: string) {
  filterStore.toggleFeatureCluster(featureId)
}

// Reset keyword filters
function resetKeywordFilters() {
  filterStore.clearKeywords()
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
