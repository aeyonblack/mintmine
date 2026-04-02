/**
 * useSearch Composable
 *
 * Orchestrates search operations with streaming support.
 * Manages search state, progress tracking, and cancellation.
 */
import { ref, computed, type Ref, type ComputedRef } from 'vue'
import type {
    UnifiedSearchRequest,
    UnifiedSearchResponse,
    NormalizedResult,
} from '@/types/search'
import type { ApiError } from '@/types/api'
import { streamSearch, search } from '@/services/search'

// =============================================================================
// Types
// =============================================================================

export interface SourceProgress {
    id: string
    status: 'pending' | 'searching' | 'complete' | 'error'
    count?: number
}

export interface UseSearchReturn {
    // State
    results: Ref<NormalizedResult[]>
    response: Ref<UnifiedSearchResponse | null>
    isSearching: Ref<boolean>
    error: Ref<ApiError | null>
    statusMessage: Ref<string>

    // Progress tracking
    sourceProgress: Ref<Map<string, SourceProgress>>
    activeSources: ComputedRef<string[]>
    completedSources: ComputedRef<string[]>

    // Methods
    executeSearch: (request: UnifiedSearchRequest, useStreaming?: boolean) => Promise<void>
    cancel: () => void
    reset: () => void
}

// =============================================================================
// Composable
// =============================================================================

export function useSearch(): UseSearchReturn {
    // Core state
    const results = ref<NormalizedResult[]>([])
    const response = ref<UnifiedSearchResponse | null>(null)
    const isSearching = ref(false)
    const error = ref<ApiError | null>(null)
    const statusMessage = ref('')

    // Progress tracking
    const sourceProgress = ref<Map<string, SourceProgress>>(new Map())

    // Cancellation
    let abortController: AbortController | null = null

    // Computed
    const activeSources = computed(() => {
        return Array.from(sourceProgress.value.values())
            .filter((s) => s.status === 'searching')
            .map((s) => s.id)
    })

    const completedSources = computed(() => {
        return Array.from(sourceProgress.value.values())
            .filter((s) => s.status === 'complete')
            .map((s) => s.id)
    })

    // =============================================================================
    // Methods
    // =============================================================================

    async function executeSearch(
        request: UnifiedSearchRequest,
        useStreaming = true
    ): Promise<void> {
        // Cancel any in-flight request
        cancel()

        // Reset state
        reset()
        isSearching.value = true
        abortController = new AbortController()

        // Initialize source progress
        for (const source of request.sources) {
            sourceProgress.value.set(source, {
                id: source,
                status: 'pending',
            })
        }

        try {
            if (useStreaming) {
                await executeStreamingSearch(request, abortController.signal)
            } else {
                await executeStandardSearch(request, abortController.signal)
            }
        } catch (e) {
            const apiError = e as ApiError
            if (apiError.code !== 'ABORTED') {
                error.value = apiError
                statusMessage.value =
                    apiError.code === 'TIMEOUT'
                        ? 'Search timed out. Try again.'
                        : apiError.message || 'Search failed.'
                markIncompleteSourcesAsError()
            }
        } finally {
            isSearching.value = false
            abortController = null
        }
    }

    // Helper for minimum delay between UI updates
    const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))
    const MIN_EVENT_DELAY = 100 // ms between progress updates for snappy feel

    async function executeStreamingSearch(
        request: UnifiedSearchRequest,
        signal: AbortSignal
    ): Promise<void> {
        statusMessage.value = 'Initializing search...'
        console.log('[useSearch] Starting streaming search for:', request.sources)

        let lastEventTime = Date.now()

        // Helper to ensure minimum delay between events
        const withMinDelay = async (fn: () => void) => {
            const elapsed = Date.now() - lastEventTime
            if (elapsed < MIN_EVENT_DELAY) {
                await delay(MIN_EVENT_DELAY - elapsed)
            }
            fn()
            lastEventTime = Date.now()
        }

        const result = await streamSearch(
            request,
            {
                onSourceStart: async (source) => {
                    await withMinDelay(() => {
                        console.log('[useSearch] Source started:', source)
                        const progress = sourceProgress.value.get(source)
                        if (progress) {
                            progress.status = 'searching'
                            sourceProgress.value = new Map(sourceProgress.value)
                        }
                    })
                },
                onSourceComplete: async (source, count) => {
                    await withMinDelay(() => {
                        console.log('[useSearch] Source complete:', source, 'count:', count)
                        const progress = sourceProgress.value.get(source)
                        if (progress) {
                            progress.status = 'complete'
                            progress.count = count // Use streaming count temporarily
                            sourceProgress.value = new Map(sourceProgress.value)
                        }
                    })
                },
                onStatus: async (message) => {
                    await withMinDelay(() => {
                        console.log('[useSearch] Status:', message)
                        statusMessage.value = message
                    })
                },
                onResult: (resp) => {
                    console.log('[useSearch] Results received:', resp.results.length, 'results')

                    response.value = resp
                    results.value = resp.results
                    statusMessage.value = 'Complete'

                    // Update counts from source_breakdown (now guaranteed one entry per source)
                    if (resp.source_breakdown) {
                        const newProgress = new Map<string, SourceProgress>()
                        sourceProgress.value.forEach((progress, source) => {
                            const sourceMeta = resp.source_breakdown.find(s => s.source === source)
                            const finalCount = sourceMeta?.final_count ?? 0

                            console.log(`[useSearch] ${source}: final_count=${finalCount}`)

                            newProgress.set(source, {
                                ...progress,
                                count: finalCount,
                                status: 'complete'
                            })
                        })
                        sourceProgress.value = newProgress
                    }
                },
                onError: (err) => {
                    console.error('[useSearch] Error:', err)
                    error.value = err
                },
            },
            signal
        )

        // Fallback: if result was returned but not set via callback
        if (result && !response.value) {
            console.log('[useSearch] Fallback result assignment:', result.results.length, 'results')
            response.value = result
            results.value = result.results
        }
    }

    async function executeStandardSearch(
        request: UnifiedSearchRequest,
        signal: AbortSignal
    ): Promise<void> {
        statusMessage.value = 'Searching...'

        // Mark all sources as searching
        for (const source of request.sources) {
            const progress = sourceProgress.value.get(source)
            if (progress) {
                progress.status = 'searching'
            }
        }
        sourceProgress.value = new Map(sourceProgress.value)

        const result = await search(request, signal)

        // Mark all sources as complete with final counts from source_breakdown
        if (result.source_breakdown) {
            result.source_breakdown.forEach((sourceMeta) => {
                const progress = sourceProgress.value.get(sourceMeta.source)
                if (progress) {
                    progress.status = 'complete'
                    progress.count = sourceMeta.final_count
                }
            })
        } else {
            // Fallback: calculate from results
            for (const source of request.sources) {
                const progress = sourceProgress.value.get(source)
                if (progress) {
                    progress.status = 'complete'
                    const count = result.results.filter((r) => r.source === source).length
                    progress.count = count
                }
            }
        }
        sourceProgress.value = new Map(sourceProgress.value)

        response.value = result
        results.value = result.results
        statusMessage.value = 'Complete'
    }

    function cancel(): void {
        if (abortController) {
            abortController.abort()
            abortController = null
        }
        isSearching.value = false
    }

    function markIncompleteSourcesAsError(): void {
        const nextProgress = new Map(sourceProgress.value)
        nextProgress.forEach((progress) => {
            if (progress.status === 'pending' || progress.status === 'searching') {
                progress.status = 'error'
            }
        })
        sourceProgress.value = nextProgress
    }

    function reset(): void {
        results.value = []
        response.value = null
        error.value = null
        statusMessage.value = ''
        sourceProgress.value = new Map()
    }

    return {
        // State
        results,
        response,
        isSearching,
        error,
        statusMessage,

        // Progress
        sourceProgress,
        activeSources,
        completedSources,

        // Methods
        executeSearch,
        cancel,
        reset,
    }
}
