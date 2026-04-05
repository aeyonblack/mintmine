/**
 * useRunDetail
 *
 * Composable for managing run detail view state.
 * Isolated from SearchView state to prevent state leakage.
 */
import { ref, computed } from 'vue'
import { useAlertsStore } from '@/stores/alerts'
import { useCanvasFilters } from '@/stores/canvasFilters'
import { useKeywordAnalytics } from '@/stores/keywordAnalytics'
import { useResultsFilter } from '@/composables/useResultsFilter'
import { getRunResults } from '@/services/alerts'
import type { Alert, AlertRun } from '@/types/alert'
import type { NormalizedResult } from '@/types/search'

export function useRunDetail() {
  const alertsStore = useAlertsStore()

  // Run detail state (isolated)
  const currentAlert = ref<Alert | null>(null)
  const currentRun = ref<AlertRun | null>(null)
  const runResults = ref<NormalizedResult[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  // Canvas filter + keyword analytics stores (scoped reset on each run load)
  const canvasFilterStore = useCanvasFilters()
  const keywordAnalyticsStore = useKeywordAnalytics()

  // Reactive filtered results driven by canvas filters — same wiring as SearchView
  const { filteredResults, activeFilters, hasFilters, filterCount } = useResultsFilter({
    results: runResults,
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

  // Sort state
  const currentSort = ref('Most Relevant')
  const sortOptions = [
    'Most Relevant',
    'Newest First',
    'Most Engagement',
    'Oldest First',
  ]

  // Canvas state - use reactive() for proper binding
  const canvasState = ref({
    open: false,
    width: 50,
  })
  const activeCanvasTab = ref('trends')

  const canvasTabs = [
    { id: 'trends', label: 'Trends' },
    { id: 'sources', label: 'Sources' },
    { id: 'keywords', label: 'Keywords' },
  ]

  // Derived computed properties
  const displayAlert = computed(() => currentAlert.value)
  const displayRun = computed(() => currentRun.value)
  const displayResults = computed(() => runResults.value)

  const breadcrumbTitle = computed(() => {
    if (!displayRun.value) return 'Run'
    return new Date(displayRun.value.started_at).toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  })

  // Keywords derived from alert query
  const keywords = computed(() => {
    if (!displayAlert.value || displayAlert.value.mode !== 'keyword') return []
    return displayAlert.value.query
      .split(';')
      .map((k) => k.trim())
      .filter(Boolean)
  })

  // Fetch run details
  async function fetchRunDetail(alertId: string, runId: string) {
    loading.value = true
    error.value = null

    try {
      // Fetch alert details
      await alertsStore.fetchAlert(alertId)
      const alert = alertsStore.currentAlert

      if (!alert) {
        throw new Error('Alert not found')
      }

      // Find the run in the runs list
      const run = alertsStore.currentRuns.find((r) => r.id === runId)
      if (!run) {
        throw new Error('Run not found')
      }

      currentAlert.value = alert
      currentRun.value = run

      // Fetch persisted results from backend
      runResults.value = await getRunResults(alertId, runId)

      // New context — clear any stale canvas filters carried over from Search
      canvasFilterStore.resetAll()

      // Trigger fresh keyword analysis for this run's results
      keywordAnalyticsStore.reset()
      if (runResults.value.length > 0) {
        keywordAnalyticsStore.analyzeKeywords(
          runResults.value,
          alert.query,
          1, // reset() set lastAnalyzedSearchId to -1, so 1 will always pass the guard
        )
      }
    } catch (e: unknown) {
      error.value = e instanceof Error ? e.message : 'Failed to load run'
      // Still set empty state to show error UI
      currentAlert.value = null
      currentRun.value = null
      runResults.value = []
    } finally {
      loading.value = false
    }
  }

  function toggleCanvas() {
    canvasState.value.open = !canvasState.value.open
  }

  function setSort(sort: string) {
    currentSort.value = sort
  }

  return {
    // State
    currentAlert,
    currentRun,
    runResults,
    loading,
    error,
    currentSort,
    sortOptions,
    // Canvas state - expose both direct ref and computed properties
    canvasState,
    canvasOpen: computed(() => canvasState.value.open),
    canvasWidth: computed(() => canvasState.value.width),
    activeCanvasTab,
    canvasTabs,
    // Computed
    displayAlert,
    displayRun,
    displayResults,
    filteredResults,
    activeFilters,
    hasFilters,
    filterCount,
    breadcrumbTitle,
    keywords,
    // Actions
    fetchRunDetail,
    toggleCanvas,
    setSort,
  }
}
