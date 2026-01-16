<script setup lang="ts">
/**
 * KeywordsTab - Container for keyword-related visualizations
 * Amber accent, creative chart types (bubble, radial, treemap)
 */
import { ref, computed, onMounted } from 'vue'
import KeywordBubbleChart from '@/components/charts/KeywordBubbleChart.vue'
import FeatureRadialChart from '@/components/charts/FeatureRadialChart.vue'
import { useCanvasFilters } from '@/stores/canvasFilters'
import {
  generateKeywords,
  generateFeatureRequests,
  calculateKeywordTotals,
  type Keyword,
  type FeatureRequest,
} from '@/mocks/keywordsMocks'
import { RotateCcw, Hash } from 'lucide-vue-next'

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

// Check if any keyword filters are active
const hasKeywordFilters = computed(() => {
  return (
    filterStore.keywords.length > 0 ||
    filterStore.featureClusters.length > 0
  )
})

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
    <Transition
      enter-active-class="transition-all duration-300 ease-out"
      leave-active-class="transition-all duration-200 ease-in"
      enter-from-class="opacity-0 translate-y-2"
      leave-to-class="opacity-0 translate-y-2"
    >
      <div
        v-if="hasKeywordFilters"
        class="fixed bottom-6 left-1/2 -translate-x-1/2 z-50"
      >
        <div class="flex items-center gap-3 px-4 py-2.5 rounded-full bg-strata-800/95 backdrop-blur-lg border border-amber-500/30 shadow-xl shadow-amber-500/10">
          <Hash :size="14" class="text-amber-400" />
          <div class="text-xs text-secondary">
            <span class="text-amber-400 font-semibold">{{ filterCount }}</span>
            {{ filterCount === 1 ? 'filter' : 'filters' }} active
          </div>
          <button
            @click="resetKeywordFilters"
            class="flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-500/20 hover:bg-amber-500/30 text-xs text-amber-300 hover:text-amber-200 transition-all"
          >
            <RotateCcw :size="12" />
            Reset
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>
