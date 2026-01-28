<script setup lang="ts">
/**
 * KeywordsTab - Container for keyword-related visualizations
 *
 * Keywords are analyzed ONCE per search in the store (triggered by search results).
 * This tab is a read-only consumer of the cached analysis.
 * When a keyword is selected, only the visual highlight changes - no recomputation.
 */
import { ref, computed } from 'vue'
import { storeToRefs } from 'pinia'
import KeywordBubbleChart from '@/components/charts/KeywordBubbleChart.vue'
import KeywordTimelineChart from '@/components/charts/KeywordTimelineChart.vue'
import FeatureRadialChart from '@/components/charts/FeatureRadialChart.vue'
import CanvasFilterPill from '@/components/canvas/CanvasFilterPill.vue'
import HeartbeatTypewriter from '@/components/ui/HeartbeatTypewriter.vue'
import { useCanvasFilters } from '@/stores/canvasFilters'
import { useKeywordAnalytics } from '@/stores/keywordAnalytics'
import { generateFeatureRequests, calculateKeywordTotals, type FeatureRequest } from '@/mocks/keywordsMocks'


const filterStore = useCanvasFilters()
const keywordStore = useKeywordAnalytics()
const { keywords: keywordsData, loading: keywordsLoading, error: keywordsError } = storeToRefs(keywordStore)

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

      <!-- Section 2: Keyword Timeline Chart -->
      <section>
        <KeywordTimelineChart
          :data="keywordsData"
          :selected-keywords="filterStore.keywords"
          @keyword-toggled="handleKeywordToggled"
        />
      </section>

      <!-- Divider -->
      <div class="h-px bg-gradient-to-r from-transparent via-strata-700 to-transparent my-8"></div>

      <!-- Section 3: Feature Requests -->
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
