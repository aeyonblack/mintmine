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

  // Canvas state
  const canvasOpen = ref(false)
  const canvasWidth = ref(50)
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

      // TODO: Fetch actual results from backend
      // For now, generate mock results based on the alert and run
      runResults.value = generateMockRunResults(alert, run)
    } catch (e: unknown) {
      error.value = e instanceof Error ? e.message : 'Failed to load run'
    } finally {
      loading.value = false
    }
  }

  function toggleCanvas() {
    canvasOpen.value = !canvasOpen.value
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
    canvasOpen,
    canvasWidth,
    activeCanvasTab,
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
 * Backend should return the actual search results stored for this run.
 */
function generateMockRunResults(alert: Alert, run: AlertRun): NormalizedResult[] {
  if (run.results_found === 0) return []

  // Generate count based on results_found
  const count = Math.min(run.results_found, 10)
  const results: NormalizedResult[] = []

  for (let i = 0; i < count; i++) {
    const sources = alert.sources
    const source = sources[i % sources.length] || 'reddit'
    const timestamp = new Date(run.started_at)
    timestamp.setHours(timestamp.getHours() - Math.floor(Math.random() * 24))

    results.push({
      id: `${source}_mock_${run.id}_${i}`,
      source_id: `mock_${run.id}_${i}`,
      result_type: source === 'reddit' ? 'post' : source === 'hackernews' ? 'story' : 'product',
      title: `Mock result from run ${i + 1}`,
      content: `This is a placeholder result. In production, actual search results from the ${source} source would be displayed here.`,
      source: source as any,
      date: timestamp.toISOString(),
      author: `user_${i}`,
      engagement: {
        upvotes: Math.floor(Math.random() * 500),
        comments: Math.floor(Math.random() * 100),
      },
      metadata: {},
    })
  }

  return results
}
