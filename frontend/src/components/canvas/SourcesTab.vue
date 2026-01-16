<script setup lang="ts">
/**
 * SourcesTab - Container for source-related visualizations
 * Bold, minimal layout with uniform purple styling
 * Layout: Source Distribution (full) | App Store + Google Play (side by side) | Engagement (full)
 * 
 * Two-level filtering:
 * 1. searchSources - Sources enabled in the search dropdown (if not included, source is completely disabled)
 * 2. filterStore.sources - Interactive canvas filter (if not selected, source is just dimmed)
 */
import { ref, computed, onMounted } from 'vue'
import SourceDistributionChart from '@/components/charts/SourceDistributionChart.vue'
import EngagementHistogram from '@/components/charts/EngagementHistogram.vue'
import StoreRatingChart from '@/components/charts/StoreRatingChart.vue'
import { useCanvasFilters } from '@/stores/canvasFilters'
import {
  generateSourceDistribution,
  generateEngagementHistogram,
  generateAppStoreRatings,
  generateGooglePlayRatings,
  calculateSourceTotals,
  type SourceDistribution,
  type EngagementBucket,
  type RatingDistribution,
} from '@/mocks/sourcesMocks'
import { RotateCcw, Layers } from 'lucide-vue-next'

const props = defineProps<{
  searchSources?: string[]  // Sources enabled in the search dropdown
}>()

const filterStore = useCanvasFilters()

// Chart data
const sourceData = ref<SourceDistribution[]>([])
const engagementData = ref<EngagementBucket[]>([])
const appStoreRatings = ref<RatingDistribution[]>([])
const googlePlayRatings = ref<RatingDistribution[]>([])

// Local engagement range state
const selectedEngagementRange = ref<{ min: number; max: number } | null>(null)

// Check if source is included in search (completely disabled if not)
function isSourceInSearch(sourceId: string): boolean {
  if (!props.searchSources || props.searchSources.length === 0) {
    return true // If no searchSources provided, all sources are enabled
  }
  return props.searchSources.includes(sourceId)
}

// Filter source data to only show sources that are in the search
const filteredSourceData = computed(() => {
  return sourceData.value.map(source => ({
    ...source,
    // Zero out count if not in search
    count: isSourceInSearch(source.id) ? source.count : 0,
    percentage: isSourceInSearch(source.id) ? source.percentage : 0,
  }))
})

// Disabled sources (not in search)
const disabledSources = computed(() => {
  if (!props.searchSources || props.searchSources.length === 0) {
    return []
  }
  const allSourceIds = ['reddit', 'hackernews', 'producthunt', 'appstore', 'googleplay']
  return allSourceIds.filter(id => !props.searchSources!.includes(id))
})

// Totals (only count enabled sources)
const totals = computed(() => calculateSourceTotals(
  sourceData.value.filter(s => isSourceInSearch(s.id))
))

// Check if App Store or Google Play is in search sources
const isAppStoreInSearch = computed(() => isSourceInSearch('appstore'))
const isGooglePlayInSearch = computed(() => isSourceInSearch('googleplay'))

// Check if App Store or Google Play is selected in canvas filter (interactive filter)
const isAppStoreSourceFiltered = computed(() => {
  return filterStore.sources.length === 0 || filterStore.sources.includes('appstore')
})

const isGooglePlaySourceFiltered = computed(() => {
  return filterStore.sources.length === 0 || filterStore.sources.includes('googleplay')
})

// Combined: is source fully active (in search AND not filtered out)
const isAppStoreActive = computed(() => isAppStoreInSearch.value && isAppStoreSourceFiltered.value)
const isGooglePlayActive = computed(() => isGooglePlayInSearch.value && isGooglePlaySourceFiltered.value)

// Disable reason for rating charts
const appStoreDisableReason = computed(() => {
  if (!isAppStoreInSearch.value) return 'not-in-search'
  if (!isAppStoreSourceFiltered.value) return 'filtered-out'
  return null
})

const googlePlayDisableReason = computed(() => {
  if (!isGooglePlayInSearch.value) return 'not-in-search'
  if (!isGooglePlaySourceFiltered.value) return 'filtered-out'
  return null
})

// Initialize data
onMounted(() => {
  sourceData.value = generateSourceDistribution()
  engagementData.value = generateEngagementHistogram()
  appStoreRatings.value = generateAppStoreRatings()
  googlePlayRatings.value = generateGooglePlayRatings()
})

// Handle source toggle - only allow if source is in search
function handleSourceToggled(sourceId: string) {
  if (!isSourceInSearch(sourceId)) return
  
  filterStore.toggleSource(sourceId)
  
  // Clear rating filters if source is deselected
  if (!filterStore.sources.includes(sourceId)) {
    if (sourceId === 'appstore') {
      filterStore.appStoreRatings = []
    } else if (sourceId === 'googleplay') {
      filterStore.googlePlayRatings = []
    }
  }
}

// Handle engagement range selection
function handleEngagementRangeSelected(range: { min: number; max: number } | null) {
  selectedEngagementRange.value = range
}

// Handle App Store rating toggle
function handleAppStoreRatingToggled(rating: number) {
  if (isAppStoreActive.value) {
    filterStore.toggleAppStoreRating(rating)
  }
}

// Handle Google Play rating toggle
function handleGooglePlayRatingToggled(rating: number) {
  if (isGooglePlayActive.value) {
    filterStore.toggleGooglePlayRating(rating)
  }
}

// Check if sources filters are active
const hasSourcesFilters = computed(() => {
  return filterStore.sources.length > 0 || 
         filterStore.appStoreRatings.length > 0 ||
         filterStore.googlePlayRatings.length > 0 ||
         selectedEngagementRange.value !== null
})

// Reset sources filters
function resetSourcesFilters() {
  filterStore.sources = []
  filterStore.appStoreRatings = []
  filterStore.googlePlayRatings = []
  selectedEngagementRange.value = null
}

// Filter count
const filterCount = computed(() => {
  let count = filterStore.sources.length
  count += filterStore.appStoreRatings.length
  count += filterStore.googlePlayRatings.length
  if (selectedEngagementRange.value) count++
  return count
})
</script>

<template>
  <div class="sources-tab space-y-10">
    <!-- Section 1: Source Distribution (full width) -->
    <section>
      <SourceDistributionChart
        :data="filteredSourceData"
        :selected-sources="filterStore.sources"
        :disabled-sources="disabledSources"
        @source-toggled="handleSourceToggled"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700/50 to-transparent"></div>

    <!-- Section 2: App Store + Google Play side by side -->
    <section class="grid grid-cols-1 md:grid-cols-2 gap-8">
      <StoreRatingChart
        :data="appStoreRatings"
        store="appstore"
        :selected-ratings="filterStore.appStoreRatings"
        :disabled="!isAppStoreActive"
        :disable-reason="appStoreDisableReason"
        @rating-toggled="handleAppStoreRatingToggled"
      />
      <StoreRatingChart
        :data="googlePlayRatings"
        store="googleplay"
        :selected-ratings="filterStore.googlePlayRatings"
        :disabled="!isGooglePlayActive"
        :disable-reason="googlePlayDisableReason"
        @rating-toggled="handleGooglePlayRatingToggled"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700/50 to-transparent"></div>

    <!-- Section 3: Engagement Distribution (full width) -->
    <section>
      <EngagementHistogram
        :data="engagementData"
        :selected-range="selectedEngagementRange"
        @range-selected="handleEngagementRangeSelected"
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
        v-if="hasSourcesFilters"
        class="fixed bottom-6 left-1/2 -translate-x-1/2 z-50"
      >
        <div class="flex items-center gap-3 px-4 py-2.5 rounded-full bg-strata-800/95 backdrop-blur-lg border border-purple-500/30 shadow-xl shadow-purple-500/10">
          <Layers :size="14" class="text-purple-400" />
          <div class="text-xs text-secondary">
            <span class="text-purple-400 font-semibold">{{ filterCount }}</span>
            {{ filterCount === 1 ? 'filter' : 'filters' }} active
          </div>
          <button
            @click="resetSourcesFilters"
            class="flex items-center gap-1.5 px-3 py-1 rounded-full bg-purple-500/20 hover:bg-purple-500/30 text-xs text-purple-300 hover:text-purple-200 transition-all"
          >
            <RotateCcw :size="12" />
            Reset
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>
