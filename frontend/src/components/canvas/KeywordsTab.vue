<script setup lang="ts">
/**
 * KeywordsTab - Container for keyword-related visualizations
 * Amber accent, creative chart types (bubble, radial, treemap)
 */
import { ref, computed, onMounted } from 'vue'
import KeywordBubbleChart from '@/components/charts/KeywordBubbleChart.vue'
import FeatureRadialChart from '@/components/charts/FeatureRadialChart.vue'
import CanvasFilterPill from '@/components/canvas/CanvasFilterPill.vue'
import { useCanvasFilters } from '@/stores/canvasFilters'
import {
  generateKeywords,
  generateFeatureRequests,
  calculateKeywordTotals,
  type Keyword,
  type FeatureRequest,
} from '@/mocks/keywordsMocks'
import { Hash } from 'lucide-vue-next'


const filterStore = useCanvasFilters()

// Chart data
const keywordsData = ref<Keyword[]>([])
const featureRequestsData = ref<FeatureRequest[]>([])

// Totals
const totals = computed(() => calculateKeywordTotals(keywordsData.value))

// Initialize data
onMounted(() => {
  keywordsData.value = generateKeywords()
  featureRequestsData.value = generateFeatureRequests()
})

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
  </div>
</template>
