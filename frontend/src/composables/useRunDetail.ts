/**
 * useRunDetail
 *
 * Composable for managing run detail view state.
 * Isolated from SearchView state to prevent state leakage.
 */
import { ref, computed } from 'vue'
import { useAlertsStore } from '@/stores/alerts'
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
    activeTab: 'trends',
  })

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

      // Generate mock results based on the alert and run
      // TODO: Replace with actual results from backend `/api/alerts/{alertId}/runs/{runId}/results`
      const results = generateMockRunResults(alert, run)
      runResults.value = results

      // Ensure data is set even if results are empty
      if (!currentAlert.value || !currentRun.value) {
        throw new Error('Failed to load run data')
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
    activeCanvasTab: computed({
      get: () => canvasState.value.activeTab,
      set: (val: string) => {
        canvasState.value.activeTab = val
      },
    }),
    canvasTabs,
    // Computed
    displayAlert,
    displayRun,
    displayResults,
    breadcrumbTitle,
    keywords,
    // Actions
    fetchRunDetail,
    toggleCanvas,
    setSort,
  }
}

/**
 * Generate mock results for a run.
 * TODO: Replace with actual results from backend endpoint once available.
 * Backend should return the actual search results stored for this run via:
 * GET /api/alerts/{alertId}/runs/{runId}/results
 */
function generateMockRunResults(alert: Alert, run: AlertRun): NormalizedResult[] {
  if (run.results_found === 0) {
    return []
  }

  // Generate count based on results_found, capped at 20 for display
  const count = Math.min(run.results_found, 20)
  const results: NormalizedResult[] = []

  // Sample titles for different search types
  const keywordSamples = {
    keyword: [
      'Discussion about ' + alert.query.split(';')[0],
      'New update in ' + alert.query.split(';')[0],
      'Best practices for ' + alert.query.split(';')[0],
      'Question about ' + alert.query.split(';')[0],
      'Review of ' + alert.query.split(';')[0],
    ],
    conversation: [
      'How do you approach ' + alert.query.substring(0, 30) + '?',
      'What are your thoughts on ' + alert.query.substring(0, 30) + '?',
      'Discussion: ' + alert.query.substring(0, 40),
      alert.query.substring(0, 50),
    ],
    review_mining: [
      'User feedback on ' + alert.query,
      'App store reviews for ' + alert.query,
      'Rating analysis for ' + alert.query,
    ],
  }

  const samples = keywordSamples[alert.mode] || keywordSamples.keyword
  const sources = alert.sources.length > 0 ? alert.sources : ['reddit']

  for (let i = 0; i < count; i++) {
    const source = sources[i % sources.length]
    const baseTime = new Date(run.started_at)
    // Vary timestamps around run start time
    const resultTime = new Date(baseTime.getTime() - Math.random() * 72 * 60 * 60 * 1000)

    const resultType =
      source === 'reddit'
        ? 'post'
        : source === 'hackernews'
          ? 'story'
          : source === 'producthunt'
            ? 'product'
            : 'post'

    results.push({
      id: `${source}_${run.id}_${i}`,
      source_id: `run_${run.id}_item_${i}`,
      result_type: resultType as any,
      title: samples[i % samples.length] + ` (${i + 1})`,
      content:
        `This is a mock result from the alert run. In production, this would be the actual content from the ${source} source that matched the search criteria "${alert.query}". ` +
        `Mock result ${i + 1} of ${count} total results found in this run.`,
      source: source as any,
      date: resultTime.toISOString(),
      author: `user_${i}`,
      engagement: {
        upvotes: Math.floor(Math.random() * 500) + 1,
        comments: Math.floor(Math.random() * 100),
      },
      metadata: source === 'reddit' ? { subreddit: 'AskReddit' } : {},
    })
  }

  return results
}
