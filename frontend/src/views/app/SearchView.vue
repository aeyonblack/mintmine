<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { generateMockResults } from '@/mocks/searchMocks'
import AppLayout from '@/layouts/AppLayout.vue'
import SearchInputPanel from '@/components/search/SearchInputPanel.vue'
import SearchActionBar from '@/components/search/SearchActionBar.vue'
import SearchResultsSection from '@/components/search/SearchResultsSection.vue'
import SearchCanvasPanel from '@/components/search/SearchCanvasPanel.vue'
import AppSelectorModal from '@/components/search/AppSelectorModal.vue'
import { ChevronRight, Feather, Hash } from 'lucide-vue-next'
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import AppStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import GooglePlayIcon from '@/assets/google-play-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'

/**
 * MintMine Search - Claude Inspired Design
 * Premium search interface with nested menus and stacked source icons
 * Uses MintMine Design System for consistent styling
 */

// Search state
const searchQuery = ref('')
const keywords = ref<string[]>([])
const currentKeyword = ref('')
const subredditSearch = ref('')

// Available sources with brand icons
const availableSources = [
  {
    id: 'reddit',
    name: 'Reddit',
    icon: RedditIcon,
    iconType: 'image' as const,
  },
  {
    id: 'hackernews',
    name: 'Hacker News',
    icon: 'hn',
    iconType: 'svg' as const,
  },
  {
    id: 'producthunt',
    name: 'Product Hunt',
    icon: ProductHuntIcon,
    iconType: 'image' as const,
  },
  {
    id: 'appstore',
    name: 'App Store',
    icon: AppStoreIcon,
    iconType: 'image' as const,
  },
  {
    id: 'googleplay',
    name: 'Google Play',
    icon: GooglePlayIcon,
    iconType: 'image' as const,
  },
]

// Selected sources (start with Reddit selected)
const selectedSources = ref<string[]>(['reddit'])

// Search modes
const searchModes = [
  {
    id: 'keyword',
    name: 'Keyword',
    description: 'Search using keywords separated by semicolons',
    icon: Hash,
  },
  {
    id: 'conversation',
    name: 'Conversation',
    description: 'Ask questions in natural language',
    icon: Feather,
  },
]

const selectedMode = ref('conversation')

// Popular subreddits
const popularSubreddits = [
  'AskReddit',
  'programming',
  'webdev',
  'javascript',
  'learnprogramming',
  'technology',
  'startups',
  'Entrepreneur',
  'smallbusiness',
  'marketing',
  'SaaS',
  'productivity',
]

const selectedSubreddits = ref<string[]>([])

// Search results state
const searchResults = ref<any[]>([])
const hasSearched = ref(false)
const currentSort = ref('Most Relevant')
const isTracking = ref(false)
const sortOptions = ['Most Relevant', 'Newest', 'Oldest', 'Most Discussed']

// Canvas panel state
const canvasOpen = ref(false)
const windowWidth = ref(window.innerWidth)
const canvasWidth = 50 // Fixed 50% width
const canvasTabs = [
  { id: 'trends', label: 'Trends' },
  { id: 'sources', label: 'Sources' },
  { id: 'audience', label: 'Audience' },
  { id: 'keywords', label: 'Keywords' },
]
const activeCanvasTab = ref(canvasTabs[0]?.id ?? 'trends')

// App Selector Modal state
const appSelectorOpen = ref(false)
const selectedAppTargets = ref<Record<string, string>>({})

// Check if app stores are selected
const hasAppStoreSources = computed(() => {
  return selectedSources.value.includes('googleplay') || selectedSources.value.includes('appstore')
})

// Filter to only app store sources for the modal
const appStoreSources = computed(() => {
  return selectedSources.value.filter((s) => s === 'googleplay' || s === 'appstore')
})

// Handle window resize
const handleWindowResize = () => {
  windowWidth.value = window.innerWidth
}

// Computed
const searchKeywords = computed(() => {
  if (selectedMode.value === 'keyword') {
    return keywords.value
  }
  return searchQuery.value.split(' ').filter((w) => w.length > 3)
})

const handleSearch = () => {
  let query = searchQuery.value
  if (selectedMode.value === 'keyword') {
    // Add current keyword if any
    const allKeywords = [...keywords.value]
    if (currentKeyword.value.trim()) {
      allKeywords.push(currentKeyword.value.trim())
    }
    query = allKeywords.join('; ')
  }

  // If app stores are selected, show the app selector modal first
  if (hasAppStoreSources.value && Object.keys(selectedAppTargets.value).length === 0) {
    appSelectorOpen.value = true
    return
  }

  console.log('Search:', {
    query,
    sources: selectedSources.value,
    mode: selectedMode.value,
    subreddits: selectedSubreddits.value,
    targets: selectedAppTargets.value,
  })

  hasSearched.value = true

  // TODO: Replace with actual API call
  // Mock results for demonstration
  searchResults.value = generateMockResults(selectedSources.value)
}

const handleAppSelection = (selections: Record<string, string>) => {
  selectedAppTargets.value = selections
  appSelectorOpen.value = false
  
  // Now proceed with search
  handleSearch()
}

const handleAppSelectorClose = () => {
  appSelectorOpen.value = false
}



// Action handlers
const handleTrackKeywords = (tracking: boolean) => {
  isTracking.value = tracking
  console.log('Track keywords:', searchKeywords.value, 'Tracking:', tracking)
  // TODO: Implement keyword tracking API call
}

const toggleCanvas = () => {
  canvasOpen.value = !canvasOpen.value
}

const closeCanvas = () => {
  canvasOpen.value = false
}

const handleSaveResult = (resultId: string) => {
  console.log('Save result:', resultId)
  // TODO: Implement save to library
}


onMounted(() => {
  window.addEventListener('resize', handleWindowResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleWindowResize)
})
</script>

<template>
  <div
    class="transition-all duration-500 ease-out"
    :style="canvasOpen && windowWidth >= 1280 ? { marginRight: `${canvasWidth}vw` } : {}"
  >
    <AppLayout>
      <!-- Breadcrumbs -->
      <template #breadcrumbs>
        <div class="flex items-center gap-1.5 text-sm">
          <span class="text-tertiary">Home</span>
          <ChevronRight :size="14" class="text-subtle" />
          <span class="text-primary font-medium">Search</span>
        </div>
      </template>

      <!-- Page Header -->
      <template #page-header>
        <Transition
          enter-active-class="transition-all duration-500 ease-out"
          leave-active-class="transition-all duration-500 ease-out"
          enter-from-class="opacity-0 -translate-y-4"
          leave-to-class="opacity-0 -translate-y-4"
        >
          <div v-if="!hasSearched" class="mb">
            <h1 class="text-3xl font-medium text-primary mb-2">Search</h1>
            <p class="text-tertiary">Discover insights across platforms</p>
          </div>
        </Transition>
      </template>

      <!-- Main Content - Fixed height with scroll only for results -->
      <div class="flex flex-col min-h-full max-w-5xl mx-auto px-2 md:px-0">
        <div class="sticky top-0 z-30 bg-base">
          <SearchInputPanel
            v-model:searchQuery="searchQuery"
            v-model:keywords="keywords"
            v-model:currentKeyword="currentKeyword"
            v-model:selectedMode="selectedMode"
            v-model:selectedSources="selectedSources"
            v-model:selectedSubreddits="selectedSubreddits"
            v-model:subredditSearch="subredditSearch"
            :available-sources="availableSources"
            :search-modes="searchModes"
            :popular-subreddits="popularSubreddits"
            :has-searched="hasSearched"
            :results-count="searchResults.length"
            @search="handleSearch"
          />

          <SearchActionBar
            v-model:isTracking="isTracking"
            v-model:currentSort="currentSort"
            :has-results="searchResults.length > 0"
            :sort-options="sortOptions"
            :canvas-open="canvasOpen"
            @toggle-track="handleTrackKeywords"
            @toggle-canvas="toggleCanvas"
          />
        </div>

        <SearchResultsSection
          :results="searchResults"
          :has-searched="hasSearched"
          :keywords="searchKeywords"
          @save="handleSaveResult"
        />
      </div>
      <!-- End Main Content -->

      <SearchCanvasPanel
        v-model:activeTab="activeCanvasTab"
        :open="canvasOpen"
        :window-width="windowWidth"
        :canvas-width="canvasWidth"
        :tabs="canvasTabs"
        :search-sources="selectedSources"
        @close="closeCanvas"
      />

      <!-- App Selector Modal -->
      <AppSelectorModal
        :open="appSelectorOpen"
        :query="searchQuery"
        :sources="appStoreSources"
        @close="handleAppSelectorClose"
        @confirm="handleAppSelection"
      />
    </AppLayout>
  </div>
</template>
