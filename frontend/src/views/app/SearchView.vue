<script setup lang="ts">
import { ref, computed, defineAsyncComponent, onMounted, onBeforeUnmount, watch, provide } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '@/layouts/AppLayout.vue'
import SearchInputPanel from '@/components/search/SearchInputPanel.vue'
import SearchActionBar from '@/components/search/SearchActionBar.vue'
import SearchResultsSection from '@/components/search/SearchResultsSection.vue'
import SearchCanvasPanel from '@/components/search/SearchCanvasPanel.vue'
import SearchLoader from '@/components/search/SearchLoader.vue'
import AppSelectorModal from '@/components/search/AppSelectorModal.vue'
import FilterIndicator from '@/components/search/FilterIndicator.vue'
import CreateAlertModal from '@/components/alerts/CreateAlertModal.vue'
import { useToast } from '@/composables/useToast'
import { useAlertsStore } from '@/stores/alerts'
import { formatNextAlert } from '@/utils/alerts'
import { useSearch } from '@/composables/useSearch'
import { useReviewPagination } from '@/composables/useReviewPagination'
import { useResultsFilter } from '@/composables/useResultsFilter'
import { useCanvasFilters } from '@/stores/canvasFilters'
import { useKeywordAnalytics } from '@/stores/keywordAnalytics'
import { useSearchState } from '@/stores/searchState'
import { useAuthStore } from '@/stores/auth'
import { sortResults, SORT_OPTIONS } from '@/utils/sortResults'
import {
  DEFAULT_CANVAS_SPLIT_VW,
  DESKTOP_CANVAS_SPLIT_BREAKPOINT,
  getCanvasPanelWidthVw,
} from '@/utils/canvasLayout'
import { isApiError } from '@/types/api'
import type { NormalizedResult, SourceId, SearchMode, SearchReach, TimeRange } from '@/types/search'
import type { AlertCreate } from '@/types/alert'
import type { ThreadSource } from '@/types/thread'
import { trackResultOpen } from '@/services/engagement'
import { ChevronRight, Feather, Hash, ArrowUp } from 'lucide-vue-next'
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'
import { buildUpgradePath, isBillingErrorCode } from '@/utils/billingAccess'
import { SUBREDDIT_OPTIONS } from '@/data/subreddits'
import { normalizeSubredditKey } from '@/services/subreddits'
import {
  getAllowedSearchReaches,
  getAllowedSearchTimeRanges,
  isBuilderPlanActive,
} from '@/utils/planAccess'

/**
 * MintMine Search - Two-State Layout
 * Empty State: Centered search box with personalized greeting
 * Feed State: Sticky search bar with results below
 */

const authStore = useAuthStore()
const route = useRoute()
const currentHour = ref(new Date().getHours())
let greetingClockTimer: number | null = null

const userName = computed(() => authStore.displayName || 'there')
const SubredditMapModal = defineAsyncComponent(
  () => import('@/components/search/SubredditMapModal.vue'),
)
const subredditMapOpen = ref(false)
const subredditMapMounted = ref(false)

const greeting = computed(() => {
  const hour = currentHour.value
  if (hour < 12) return `Good morning, ${userName.value}!`
  if (hour < 17) return `Good afternoon, ${userName.value}!`
  return `Good evening, ${userName.value}!`
})

// Search state store (persists across navigation)
const searchStore = useSearchState()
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
  // Hidden for now - can be re-enabled for future updates
  // {
  //   id: 'appstore',
  //   name: 'App Store',
  //   icon: AppStoreIcon,
  //   iconType: 'image' as const,
  // },
  // {
  //   id: 'googleplay',
  //   name: 'Google Play',
  //   icon: GooglePlayIcon,
  //   iconType: 'image' as const,
  // },
]

// Search modes
// Mode configuration: sources and depth values
const MODE_CONFIG = {
  keyword: {
    allowedSources: ['reddit', 'hackernews', 'producthunt'] as SourceId[],
    depthValues: { quick: 50, standard: 100, deep: 500 },
    placeholder: 'Enter keywords to track (e.g., "invoicing", "email marketing")',
  },
  conversation: {
    allowedSources: ['reddit', 'hackernews', 'producthunt'] as SourceId[],
    depthValues: { quick: 50, standard: 100, deep: 500 },
    placeholder: 'Ask a question in natural language',
  },
  review_mining: {
    allowedSources: ['googleplay', 'appstore'] as SourceId[],
    depthValues: { quick: 100, standard: 250, deep: 500 },
    placeholder: 'Enter app name or category (e.g., "Notion", "budgeting app")',
  },
} as const

const searchModes = [
  {
    id: 'keyword' as const,
    name: 'Keyword',
    description: 'Search using multiple keywords',
    icon: Hash,
  },
  {
    id: 'conversation' as const,
    name: 'Conversation',
    description: 'Ask questions in natural language',
    icon: Feather,
  },
  // Hidden for now - can be re-enabled for future updates
  // {
  //   id: 'review_mining' as const,
  //   name: 'Review Mining',
  //   description: 'Analyze app store reviews for insights',
  //   icon: Star,
  // },
]

const availableTimeRanges = computed<TimeRange[]>(() =>
  getAllowedSearchTimeRanges(authStore.appUser),
)

const availableReaches = computed<SearchReach[]>(() =>
  getAllowedSearchReaches(authStore.appUser, searchStore.selectedTimeRange),
)

const showProSearchLocks = computed(() => isBuilderPlanActive(authStore.appUser))

const proSearchUpgradePath = computed(() =>
  showProSearchLocks.value
    ? buildUpgradePath({
        nextPath: route.fullPath,
        plan: 'pro',
        reason: 'feature_not_available',
        intent: 'search',
      })
    : null,
)

watch(
  [availableTimeRanges, () => searchStore.selectedTimeRange],
  ([allowedTimeRanges, selectedTimeRange]) => {
    if (allowedTimeRanges.includes(selectedTimeRange)) {
      return
    }
    searchStore.setTimeRange(allowedTimeRanges.includes('month') ? 'month' : allowedTimeRanges[0])
  },
  { immediate: true },
)

watch(
  [availableReaches, () => searchStore.selectedReach],
  ([allowedReaches, selectedReach]) => {
    if (allowedReaches.includes(selectedReach)) {
      return
    }
    searchStore.setReach(allowedReaches.includes('standard') ? 'standard' : allowedReaches[0])
  },
  { immediate: true },
)

watch(
  () => searchStore.selectedSources.includes('reddit'),
  (hasRedditSource) => {
    if (hasRedditSource) return

    subredditMapOpen.value = false

    if (searchStore.selectedSubreddits.length > 0) {
      searchStore.setSubreddits([])
    }
    if (searchStore.subredditSearch) {
      searchStore.setSubredditSearch('')
    }
  },
  { immediate: true },
)

const subredditOptions = SUBREDDIT_OPTIONS

// Map reach to total result cap
const reachToResultLimit = computed(() => {
  const config = MODE_CONFIG[searchStore.selectedMode]
  return config.depthValues
})

// Search composable
const {
  results: searchResults,
  isSearching,
  sourceProgress,
  statusMessage,
  executeSearch,
  reset: resetSearch,
} = useSearch()

// Thread detail composable
import { useThreadDetail } from '@/composables/useThreadDetail'
const {
  threadDetail,
  isLoading: isThreadLoading,
  error: threadError,
  activeResultId,
  isThreadViewActive,
  selectResult,
  closeThreadView,
  retry: retryThreadFetch,
} = useThreadDetail()

// Review pagination composable (for review mining mode)
const {
  reviews: paginatedReviewsComposable,
  isLoading: isPaginationLoading,
  hasMore: hasMoreReviews,
  totalLoaded,
  initialize: initializePagination,
  loadMore: loadMoreReviews,
  reset: resetPagination,
} = useReviewPagination()

// Sync pagination results to store
watch(paginatedReviewsComposable, (reviews) => {
  searchStore.setPaginatedReviews(reviews)
})

// UI state
const sortOptions = SORT_OPTIONS

// Provide active results to child components (canvas panel uses this)
// Use paginated reviews when in pagination mode, otherwise use regular search results
const activeResults = computed(() => {
  return searchStore.usingPagination ? searchStore.paginatedReviews : searchStore.searchResults
})
provide('searchResults', activeResults)

// Provide total results count for display in tabs
provide(
  'totalResults',
  computed(() => activeResults.value.length),
)

// Provide search query for analytics
provide('searchQuery', computed(() => searchStore.searchQuery))
provide('searchTimeRange', computed(() => searchStore.selectedTimeRange))

// Canvas filters store
const canvasFilterStore = useCanvasFilters()

// Apply canvas filters to results (chart-driven filtering)
const { filteredResults, activeFilters } = useResultsFilter({
  results: activeResults,
  dateRange: computed(() => canvasFilterStore.dateRange),
  sentiments: computed(() => canvasFilterStore.sentiments),
  sources: computed(() => canvasFilterStore.sources),
  subreddits: computed(() => canvasFilterStore.subreddits),
  appStoreRatings: computed(() => canvasFilterStore.appStoreRatings),
  googlePlayRatings: computed(() => canvasFilterStore.googlePlayRatings),
  engagementRange: computed(() => {
    if (!canvasFilterStore.commentRange) return null
    return { min: canvasFilterStore.commentRange[0], max: canvasFilterStore.commentRange[1] }
  }),
  keywordWords: computed(() => canvasFilterStore.keywordWords),
})

// Provide filtered results to canvas tabs for composable filtering
provide('filteredResults', filteredResults)

// Provide unfiltered results to trends tab so it can show full timeline
// useTrendsAggregation will handle date range filtering visually
provide('trendResults', activeResults)

// Keyword analytics store (single source of truth)
const keywordAnalyticsStore = useKeywordAnalytics()
const keywordAnalysisId = ref(0)

// Provide thread state for canvas panel
provide('threadDetail', threadDetail)
provide('isThreadViewActive', isThreadViewActive)
provide('isThreadLoading', isThreadLoading)
provide('threadError', threadError)

// Sync search results from composable to store
watch(searchResults, (results) => {
  searchStore.setSearchResults(results)
})

// Watch for search completion
watch(isSearching, (searching, wasSearching) => {
  if (wasSearching && !searching && searchStore.searchResults.length > 0) {
    searchStore.setShowResults(true)
  }
})

// Trigger keyword analysis ONLY when fresh search results arrive
watch(() => searchStore.searchResults, (newResults) => {
  if (newResults.length === 0) {
    keywordAnalyticsStore.reset()
    return
  }
  keywordAnalysisId.value += 1
  keywordAnalyticsStore.analyzeKeywords(
    newResults,
    searchStore.searchQuery,
    keywordAnalysisId.value,
    searchStore.selectedTimeRange,
  )
})

// Trigger keyword re-analysis when paginated reviews update (loading more pages)
watch(() => searchStore.paginatedReviews, (newReviews) => {
  // Only re-analyze if we're in pagination mode and have reviews
  if (!searchStore.usingPagination || newReviews.length === 0) {
    return
  }
  // Use forceReanalyze since the searchId hasn't changed
  keywordAnalyticsStore.forceReanalyze(newReviews, searchStore.searchQuery, searchStore.selectedTimeRange)
})

// Canvas panel state
const windowWidth = ref(window.innerWidth)
const canvasSplitWidth = DEFAULT_CANVAS_SPLIT_VW
const canvasWidth = computed(() => getCanvasPanelWidthVw(canvasSplitWidth, windowWidth.value))
const isDesktopCanvasSplit = computed(
  () => searchStore.canvasOpen && windowWidth.value >= DESKTOP_CANVAS_SPLIT_BREAKPOINT,
)
const canvasTabs = [
  { id: 'trends', label: 'Trends' },
  { id: 'sources', label: 'Sources' },
  // { id: 'audience', label: 'Audience' },
  { id: 'keywords', label: 'Keywords' },
]

// App Selector Modal state
const appSelectorOpen = ref(false)

// Create Alert Modal state
const createAlertModalOpen = ref(false)
const { success: showSuccessToast, error: showErrorToast } = useToast()
const alertsStore = useAlertsStore()

// Handle create alert button click
function handleCreateAlertClick() {
  createAlertModalOpen.value = true
}

// Handle alert creation
async function handleAlertCreated(alertConfig: AlertCreate) {
  try {
    const created = await alertsStore.create(alertConfig)
    const nextAlert = created?.next_run_at ? formatNextAlert(created.next_run_at) : 'Scheduled'
    showSuccessToast('Alert Created Successfully!', `Next alert: ${nextAlert}`)
  } catch (e: unknown) {
    if (isApiError(e) && isBillingErrorCode(e.code)) return
    showErrorToast(
      'Failed to create alert',
      e instanceof Error ? e.message : 'Unknown error'
    )
  }
}

// Check if app stores are selected
const hasAppStoreSources = computed(() => {
  return searchStore.selectedSources.includes('googleplay') || searchStore.selectedSources.includes('appstore')
})

// Filter to only app store sources for the modal
const appStoreSources = computed(() => {
  return searchStore.selectedSources.filter((s) => s === 'googleplay' || s === 'appstore')
})

// Handle window resize
const handleWindowResize = () => {
  windowWidth.value = window.innerWidth
}

// Computed
const searchKeywords = computed(() => {
  // If canvas keyword filters are active, use those for highlighting (priority)
  if (canvasFilterStore.keywordWords.length > 0) {
    return canvasFilterStore.keywordWords
  }
  // Conversation mode: no keyword highlighting
  if (searchStore.selectedMode === 'conversation') {
    return []
  }
  // Keyword mode: return user-entered keywords for highlighting and context snippets
  return searchStore.keywords
})

// Apply sorting to filtered results
const sortedResults = computed(() => {
  return sortResults(filteredResults.value, searchStore.currentSort)
})

// Computed loading state (either regular search or pagination)
const isLoadingResults = computed(() => {
  return searchStore.usingPagination ? isPaginationLoading.value : isSearching.value
})

// Create sourceProgress for pagination mode
const paginationSourceProgress = computed(() => {
  const progress = new Map()

  if (searchStore.usingPagination && searchStore.selectedAppTargets) {
    // Get sources that have app targets selected
    const activeSources = Object.keys(searchStore.selectedAppTargets)

    activeSources.forEach((source) => {
      progress.set(source, {
        id: source,
        status: isPaginationLoading.value ? 'searching' : 'complete',
        count: 0,
      })
    })
  }

  return progress
})

// Combined sourceProgress for loader
const loaderSourceProgress = computed(() => {
  return searchStore.usingPagination ? paginationSourceProgress.value : sourceProgress.value
})

const handleSearch = async () => {
  // Construct effective query based on mode
  let query = searchStore.searchQuery
  if (searchStore.selectedMode === 'keyword') {
    // Add current keyword if any
    const allKeywords = [...searchStore.keywords]
    if (searchStore.currentKeyword.trim()) {
      allKeywords.push(searchStore.currentKeyword.trim())
    }
    query = allKeywords.join('; ')
  }

  // Validate query is not empty
  if (!query.trim()) {
    return
  }

  // Store effective query for app selector modal
  searchStore.setEffectiveQuery(query)

  // If app stores are selected, ALWAYS show the app selector modal first
  // This lets users pick which apps to analyze for every search
  if (hasAppStoreSources.value) {
    appSelectorOpen.value = true
    return
  }

  searchStore.setHasSearched(true)
  searchStore.setShowResults(false)

  // Execute search using the composable
  await executeSearch({
    query,
    sources: searchStore.selectedSources as SourceId[],
    mode: searchStore.selectedMode as SearchMode,
    targets:
      Object.keys(searchStore.selectedAppTargets).length > 0 ? searchStore.selectedAppTargets : undefined,
    filters: {
      subreddits: searchStore.selectedSubreddits,
      time_range: searchStore.selectedTimeRange,
      result_limit: reachToResultLimit.value[searchStore.selectedReach],
    },
  })
}

const handleAppSelection = async (selections: Record<string, string>) => {
  searchStore.setSelectedAppTargets(selections)
  appSelectorOpen.value = false

  // Proceed directly with search (don't call handleSearch which would reopen modal)
  searchStore.setHasSearched(true)
  searchStore.setShowResults(false)

  // For review mining mode, use pagination instead of streaming search
  if (searchStore.selectedMode === 'review_mining') {
    searchStore.setUsingPagination(true)

    // Build source configs for all selected sources
    const sourceConfigs = Object.entries(selections)
      .map(([source, appId]) => ({
        app_id: appId,
        source: source as 'googleplay' | 'appstore',
      }))
      .filter((config) => config.app_id) // Only include sources with app IDs

    if (sourceConfigs.length > 0) {
      await initializePagination(sourceConfigs, 100) // Initial batch: 100 reviews
      searchStore.setShowResults(true)

      // Trigger keyword analysis for the initial paginated reviews
      if (searchStore.paginatedReviews.length > 0) {
        keywordAnalysisId.value += 1
        keywordAnalyticsStore.analyzeKeywords(
          searchStore.paginatedReviews,
          searchStore.searchQuery,
          keywordAnalysisId.value,
          searchStore.selectedTimeRange,
        )
      }
    }
  } else {
    // Standard search for other modes
    searchStore.setUsingPagination(false)

    await executeSearch({
      query: '',
      sources: searchStore.selectedSources as SourceId[],
      mode: searchStore.selectedMode as SearchMode,
      targets: selections,
      filters: {
        subreddits: searchStore.selectedSubreddits,
        time_range: searchStore.selectedTimeRange,
        result_limit: reachToResultLimit.value[searchStore.selectedReach],
      },
    })
  }
}

const handleAppSelectorClose = () => {
  appSelectorOpen.value = false
}

const handleOpenSubredditMap = () => {
  subredditMapMounted.value = true
  searchStore.setSubredditSearch('')
  subredditMapOpen.value = true
}

const handleCloseSubredditMap = () => {
  subredditMapOpen.value = false
}

const handleApplySubredditMap = (selectedSubreddits: string[]) => {
  searchStore.setSubreddits(selectedSubreddits)
  searchStore.setSubredditSearch('')
  subredditMapOpen.value = false
}

// handleLoadComplete is now handled by watching isSearching

// Action handlers
const toggleCanvas = () => {
  searchStore.setCanvasOpen(!searchStore.canvasOpen)
}

const closeCanvas = () => {
  searchStore.setCanvasOpen(false)
}

const handleSaveResult = (resultId: string) => {
  console.log('Save result:', resultId)
  // TODO: Implement save to library
}

// Handle result click - open thread detail view
const handleResultClick = async (result: NormalizedResult) => {
  trackResultOpen(result, {
    mode: searchStore.selectedMode,
  })

  // Only open for sources that support thread view
  const threadSources: ThreadSource[] = ['reddit', 'hackernews', 'producthunt']
  if (!threadSources.includes(result.source)) {
    return
  }

  // Open canvas if not already open
  if (!searchStore.canvasOpen) {
    searchStore.setCanvasOpen(true)
  }

  // Use source_id (original ID) not id (which is prefixed with source)
  const itemId = result.source_id || result.id
  await selectResult(itemId, result.source as ThreadSource)
}

// Handle back from thread view
const handleThreadBack = () => {
  closeThreadView()
}

// Canvas filter handlers
const handleClearFilter = (type: string, label: string) => {
  if (type === 'dateRange') {
    canvasFilterStore.setDateRange(null)
  } else if (type === 'sentiment') {
    // Convert label back to sentiment value
    const sentiment = label.toLowerCase() as 'positive' | 'neutral' | 'negative'
    canvasFilterStore.toggleSentiment(sentiment)
  } else if (type === 'source') {
    // Extract source ID from label (e.g., "Reddit" -> "reddit")
    const sourceId = label.toLowerCase().replace(' ', '')
    canvasFilterStore.toggleSource(sourceId)
  } else if (type === 'subreddit') {
    canvasFilterStore.toggleSubreddit(normalizeSubredditKey(label))
  } else if (type === 'appstoreRating') {
    // Extract rating number from label (e.g., "4+ stars (App Store)" -> 4)
    const rating = parseInt(label.match(/(\d+)/)?.[1] || '0')
    canvasFilterStore.toggleAppStoreRating(rating)
  } else if (type === 'googleplayRating') {
    // Extract rating number from label (e.g., "5+ stars (Google Play)" -> 5)
    const rating = parseInt(label.match(/(\d+)/)?.[1] || '0')
    canvasFilterStore.toggleGooglePlayRating(rating)
  } else if (type === 'engagement') {
    canvasFilterStore.setCommentRange(null)
  } else if (type === 'keyword') {
    // Remove keyword from the words array
    const idx = canvasFilterStore.keywordWords.indexOf(label)
    if (idx > -1) {
      canvasFilterStore.keywordWords.splice(idx, 1)
    }
  }
}

const handleClearAllFilters = () => {
  canvasFilterStore.resetAll()
}

// Scroll-to-top functionality
const showScrollTop = ref(false)
const scrollThreshold = 300 // Show button after scrolling 300px

const handleScroll = () => {
  const mainElement = document.querySelector('main')
  if (mainElement) {
    showScrollTop.value = mainElement.scrollTop > scrollThreshold
  }
}

const scrollToTop = () => {
  const mainElement = document.querySelector('main')
  if (mainElement) {
    mainElement.scrollTo({ top: 0, behavior: 'smooth' })
  }
}

onMounted(() => {
  window.addEventListener('resize', handleWindowResize)
  currentHour.value = new Date().getHours()
  greetingClockTimer = window.setInterval(() => {
    currentHour.value = new Date().getHours()
  }, 60_000)
  // Add scroll listener to main element
  const mainElement = document.querySelector('main')
  if (mainElement) {
    mainElement.addEventListener('scroll', handleScroll)
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleWindowResize)
  if (greetingClockTimer !== null) {
    window.clearInterval(greetingClockTimer)
    greetingClockTimer = null
  }
  const mainElement = document.querySelector('main')
  if (mainElement) {
    mainElement.removeEventListener('scroll', handleScroll)
  }
})

// Watch for mode changes and reset to empty search state
watch(() => searchStore.selectedMode, (newMode) => {
  const config = MODE_CONFIG[newMode]

  // Reset to first allowed source for the new mode if available
  const firstSource = config.allowedSources[0]
  if (firstSource) {
    searchStore.setSources([firstSource])
  }

  // Reset to empty search state in store
  searchStore.resetToEmpty()

  // Clear search results from composables
  resetSearch()
  resetPagination()
})
</script>

<template>
  <div
    class="transition-all duration-500 ease-out"
    :style="isDesktopCanvasSplit ? { marginRight: `${canvasSplitWidth}vw` } : {}"
  >
    <AppLayout :align-content-right="isDesktopCanvasSplit">
      <!-- Breadcrumbs (always visible) -->
      <template #breadcrumbs>
        <div class="flex items-center gap-1.5 text-sm">
          <span class="text-tertiary">Home</span>
          <ChevronRight :size="14" class="text-subtle" />
          <span class="text-primary font-medium">Search</span>
        </div>
      </template>

      <!-- Page Header (hidden - we handle our own) -->
      <template #page-header>
        <div></div>
      </template>

      <!-- Empty State: Centered Layout -->
      <Transition
        enter-active-class="transition-all duration-500 ease-out"
        leave-active-class="transition-all duration-300 ease-in"
        enter-from-class="opacity-0 scale-95"
        leave-to-class="opacity-0 scale-95 -translate-y-8"
      >
        <div
          v-if="!searchStore.hasSearched"
          class="relative flex items-start justify-center min-h-[calc(100vh-120px)] px-4 pt-[25vh]"
        >
          <!-- Search box at exact vertical center -->
          <div class="relative w-full max-w-4xl">
            <!-- Greeting floats above search box using absolute positioning -->
            <div class="absolute bottom-full left-0 right-0 mb-6 text-center">
              <h1 class="text-4xl md:text-5xl font-semibold text-primary tracking-tight">
                {{ greeting }}
              </h1>
            </div>

            <!-- Search Box - this is the anchor at exact vertical center -->
            <SearchInputPanel
              v-model:searchQuery="searchStore.searchQuery"
              v-model:keywords="searchStore.keywords"
              v-model:currentKeyword="searchStore.currentKeyword"
              v-model:selectedMode="searchStore.selectedMode"
              v-model:selectedSources="searchStore.selectedSources"
              v-model:selectedSubreddits="searchStore.selectedSubreddits"
              v-model:subredditSearch="searchStore.subredditSearch"
              v-model:selectedTimeRange="searchStore.selectedTimeRange"
              v-model:selectedReach="searchStore.selectedReach"
              :available-sources="availableSources"
              :search-modes="searchModes"
              :subreddit-options="subredditOptions"
              :has-searched="searchStore.hasSearched"
              :results-count="searchStore.usingPagination ? totalLoaded : searchStore.searchResults.length"
              :mode-placeholder="MODE_CONFIG[searchStore.selectedMode].placeholder"
              :allowed-sources="MODE_CONFIG[searchStore.selectedMode].allowedSources"
              :depth-values="reachToResultLimit"
              :available-time-ranges="availableTimeRanges"
              :available-reaches="availableReaches"
              :show-pro-upgrade-hints="showProSearchLocks"
              :pro-upgrade-path="proSearchUpgradePath"
              @search="handleSearch"
              @open-subreddit-map="handleOpenSubredditMap"
            />
          </div>
        </div>
      </Transition>

      <!-- Feed State: Sticky Search + Results -->
      <Transition
        enter-active-class="transition-all duration-500 ease-out delay-100"
        leave-active-class="transition-all duration-300 ease-in"
        enter-from-class="opacity-0 translate-y-4"
        leave-to-class="opacity-0"
      >
        <div
          v-if="searchStore.hasSearched"
          class="mx-auto flex min-h-full max-w-6xl flex-col px-2 md:px-0"
        >
          <!-- Sticky Search Bar (compact spacing) -->
          <div class="sticky top-0 z-30 bg-base pt-2">
            <SearchInputPanel
              v-model:searchQuery="searchStore.searchQuery"
              v-model:keywords="searchStore.keywords"
              v-model:currentKeyword="searchStore.currentKeyword"
              v-model:selectedMode="searchStore.selectedMode"
              v-model:selectedSources="searchStore.selectedSources"
              v-model:selectedSubreddits="searchStore.selectedSubreddits"
              v-model:subredditSearch="searchStore.subredditSearch"
              v-model:selectedTimeRange="searchStore.selectedTimeRange"
              v-model:selectedReach="searchStore.selectedReach"
              :available-sources="availableSources"
              :search-modes="searchModes"
              :subreddit-options="subredditOptions"
              :has-searched="searchStore.hasSearched"
              :results-count="searchStore.usingPagination ? totalLoaded : searchStore.searchResults.length"
              :mode-placeholder="MODE_CONFIG[searchStore.selectedMode].placeholder"
              :allowed-sources="MODE_CONFIG[searchStore.selectedMode].allowedSources"
              :depth-values="reachToResultLimit"
              :available-time-ranges="availableTimeRanges"
              :available-reaches="availableReaches"
              :show-pro-upgrade-hints="showProSearchLocks"
              :pro-upgrade-path="proSearchUpgradePath"
              @search="handleSearch"
              @open-subreddit-map="handleOpenSubredditMap"
            />

            <SearchActionBar
              v-model:currentSort="searchStore.currentSort"
              :has-results="searchStore.showResults"
              :sort-options="sortOptions"
              :canvas-open="searchStore.canvasOpen"
              @create-alert="handleCreateAlertClick"
              @toggle-canvas="toggleCanvas"
            />

            <div class="pt-2">
              <FilterIndicator
                v-if="activeFilters.length > 0 && searchStore.showResults"
                :active-filters="activeFilters"
                :total-results="activeResults.length"
                :filtered-results="sortedResults.length"
                @clear-filter="handleClearFilter"
                @clear-all="handleClearAllFilters"
              />
            </div>
          </div>

          <!-- Search Loader -->
          <SearchLoader
            :is-loading="isLoadingResults"
            :source-progress="loaderSourceProgress"
            :status-message="
              searchStore.usingPagination ? (isPaginationLoading ? 'Loading reviews...' : '') : statusMessage
            "
          />

          <!-- Results -->
          <Transition
            enter-active-class="transition-all duration-500 ease-out"
            enter-from-class="opacity-0 translate-y-4"
          >
            <SearchResultsSection
              v-if="searchStore.showResults"
              :results="sortedResults"
              :has-searched="searchStore.hasSearched"
              :keywords="searchKeywords"
              :active-result-id="activeResultId"
              @save="handleSaveResult"
              @result-click="handleResultClick"
            />
          </Transition>

          <!-- Infinite Scroll Trigger (Review Mining Mode Only) -->
          <div v-if="searchStore.usingPagination && searchStore.showResults" class="flex flex-col items-center gap-4 py-8">
            <!-- Loading indicator -->
            <div v-if="isPaginationLoading" class="flex items-center gap-3 text-sm text-secondary">
              <div
                class="w-4 h-4 border-2 border-info border-t-transparent rounded-full animate-spin"
              />
              <span>Loading more reviews...</span>
            </div>

            <!-- Load More Button -->
            <button
              v-else-if="hasMoreReviews"
              @click="loadMoreReviews(50)"
              class="px-6 py-3 rounded-xl text-sm font-medium bg-strata-800 hover:bg-strata-700 text-primary border border-strata-700 hover:border-strata-600 transition-all shadow-lg"
            >
              Load More Reviews
            </button>

            <!-- End of results -->
            <div v-else class="text-sm text-tertiary">
              All reviews loaded · {{ totalLoaded }} total
            </div>

            <!-- Progress indicator -->
            <div class="text-xs text-tertiary">
              {{ totalLoaded }} reviews loaded
              <span v-if="hasMoreReviews"> · More available</span>
            </div>
          </div>
        </div>
      </Transition>

      <SearchCanvasPanel
        v-model:activeTab="searchStore.activeCanvasTab"
        :open="searchStore.canvasOpen"
        :window-width="windowWidth"
        :canvas-width="canvasWidth"
        :split-start-vw="canvasSplitWidth"
        :tabs="canvasTabs"
        :search-sources="searchStore.selectedSources"
        :search-subreddits="searchStore.selectedSubreddits"
        :search-keywords="searchKeywords"
        :thread-detail="threadDetail"
        :is-thread-view-active="isThreadViewActive"
        :is-thread-loading="isThreadLoading"
        :thread-error="threadError"
        @close="closeCanvas"
        @thread-back="handleThreadBack"
        @thread-retry="retryThreadFetch"
      />

      <!-- App Selector Modal -->
      <AppSelectorModal
        :open="appSelectorOpen"
        :query="searchStore.effectiveQuery"
        :sources="appStoreSources"
        @close="handleAppSelectorClose"
        @confirm="handleAppSelection"
      />

      <!-- Create Alert Modal -->
      <CreateAlertModal
        :open="createAlertModalOpen"
        :mode="searchStore.selectedMode"
        :query="searchStore.selectedMode === 'keyword' ? searchStore.keywords.join(' ') : searchStore.searchQuery"
        :keywords="searchStore.keywords"
        :sources="searchStore.selectedSources"
        :subreddits="searchStore.selectedSubreddits"
        :subreddit-options="subredditOptions"
        @close="createAlertModalOpen = false"
        @create="handleAlertCreated"
      />

      <SubredditMapModal
        v-if="subredditMapMounted"
        :open="subredditMapOpen"
        :initial-selected-subreddits="searchStore.selectedSubreddits"
        @close="handleCloseSubredditMap"
        @apply="handleApplySubredditMap"
      />

      <!-- Back to Top Pill Button -->
      <Transition
        enter-active-class="transition-all duration-300 ease-out"
        leave-active-class="transition-all duration-200 ease-in"
        enter-from-class="opacity-0 translate-y-4 scale-95"
        leave-to-class="opacity-0 translate-y-4 scale-95"
      >
        <button
          v-if="showScrollTop && searchStore.hasSearched"
          @click="scrollToTop"
          class="fixed bottom-8 right-8 z-40 flex items-center gap-2 px-4 py-2.5 bg-elevated border border-strata-700 rounded-full shadow-2xl hover:bg-strata-700 hover:border-strata-600 transition-all group"
        >
          <ArrowUp :size="16" class="text-secondary group-hover:text-primary transition-colors" />
          <span
            class="text-sm font-medium text-secondary group-hover:text-primary transition-colors"
            >Back to top</span
          >
        </button>
      </Transition>
    </AppLayout>
  </div>
</template>
