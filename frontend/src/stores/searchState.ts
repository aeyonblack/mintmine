/**
 * Search State Store
 * Persists SearchView state across navigation
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { NormalizedResult, SearchMode, TimeRange, SearchReach } from '@/types/search'

export const useSearchState = defineStore('searchState', () => {
  // Search input state
  const searchQuery = ref('')
  const keywords = ref<string[]>([])
  const currentKeyword = ref('')
  const subredditSearch = ref('')

  // Search mode and sources
  const selectedMode = ref<SearchMode>('keyword')
  const selectedSources = ref<string[]>(['reddit'])
  const selectedSubreddits = ref<string[]>([])
  const selectedTimeRange = ref<TimeRange>('week')
  const selectedReach = ref<SearchReach>('quick')

  // Search results
  const searchResults = ref<NormalizedResult[]>([])
  const paginatedReviews = ref<NormalizedResult[]>([])

  // UI state
  const hasSearched = ref(false)
  const showResults = ref(false)
  const usingPagination = ref(false)
  const currentSort = ref('Most Relevant')

  // Canvas state
  const canvasOpen = ref(false)
  const activeCanvasTab = ref('trends')

  // App selector state
  const selectedAppTargets = ref<Record<string, string>>({})
  const effectiveQuery = ref('')

  // Actions: Set search input
  function setSearchQuery(query: string) {
    searchQuery.value = query
  }

  function setKeywords(kws: string[]) {
    keywords.value = kws
  }

  function setCurrentKeyword(kw: string) {
    currentKeyword.value = kw
  }

  function setSubredditSearch(search: string) {
    subredditSearch.value = search
  }

  // Actions: Set search config
  function setMode(mode: SearchMode) {
    selectedMode.value = mode
  }

  function setSources(sources: string[]) {
    selectedSources.value = sources
  }

  function setSubreddits(subreddits: string[]) {
    selectedSubreddits.value = subreddits
  }

  function setTimeRange(range: TimeRange) {
    selectedTimeRange.value = range
  }

  function setReach(reach: SearchReach) {
    selectedReach.value = reach
  }

  // Actions: Set results
  function setSearchResults(results: NormalizedResult[]) {
    searchResults.value = results
  }

  function setPaginatedReviews(reviews: NormalizedResult[]) {
    paginatedReviews.value = reviews
  }

  // Actions: Set UI state
  function setHasSearched(searched: boolean) {
    hasSearched.value = searched
  }

  function setShowResults(show: boolean) {
    showResults.value = show
  }

  function setUsingPagination(using: boolean) {
    usingPagination.value = using
  }

  function setCurrentSort(sort: string) {
    currentSort.value = sort
  }

  // Actions: Canvas state
  function setCanvasOpen(open: boolean) {
    canvasOpen.value = open
  }

  function setActiveCanvasTab(tab: string) {
    activeCanvasTab.value = tab
  }

  // Actions: App selector
  function setSelectedAppTargets(targets: Record<string, string>) {
    selectedAppTargets.value = targets
  }

  function setEffectiveQuery(query: string) {
    effectiveQuery.value = query
  }

  // Reset to initial state (for mode changes)
  function resetToEmpty() {
    hasSearched.value = false
    showResults.value = false
    usingPagination.value = false
    searchQuery.value = ''
    keywords.value = []
    currentKeyword.value = ''
    searchResults.value = []
    paginatedReviews.value = []
    selectedAppTargets.value = {}
  }

  // Reset everything (full reset)
  function resetAll() {
    searchQuery.value = ''
    keywords.value = []
    currentKeyword.value = ''
    subredditSearch.value = ''
    selectedMode.value = 'keyword'
    selectedSources.value = ['reddit']
    selectedSubreddits.value = []
    selectedTimeRange.value = 'week'
    selectedReach.value = 'quick'
    searchResults.value = []
    paginatedReviews.value = []
    hasSearched.value = false
    showResults.value = false
    usingPagination.value = false
    currentSort.value = 'Most Relevant'
    canvasOpen.value = false
    activeCanvasTab.value = 'trends'
    selectedAppTargets.value = {}
    effectiveQuery.value = ''
  }

  return {
    // State
    searchQuery,
    keywords,
    currentKeyword,
    subredditSearch,
    selectedMode,
    selectedSources,
    selectedSubreddits,
    selectedTimeRange,
    selectedReach,
    searchResults,
    paginatedReviews,
    hasSearched,
    showResults,
    usingPagination,
    currentSort,
    canvasOpen,
    activeCanvasTab,
    selectedAppTargets,
    effectiveQuery,

    // Actions
    setSearchQuery,
    setKeywords,
    setCurrentKeyword,
    setSubredditSearch,
    setMode,
    setSources,
    setSubreddits,
    setTimeRange,
    setReach,
    setSearchResults,
    setPaginatedReviews,
    setHasSearched,
    setShowResults,
    setUsingPagination,
    setCurrentSort,
    setCanvasOpen,
    setActiveCanvasTab,
    setSelectedAppTargets,
    setEffectiveQuery,
    resetToEmpty,
    resetAll,
  }
})
