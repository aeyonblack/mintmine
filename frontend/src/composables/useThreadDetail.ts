/**
 * useThreadDetail Composable
 *
 * State management for thread detail view.
 * Handles fetching, loading states, and navigation.
 */
import { ref, computed, readonly } from 'vue'
import { fetchThreadDetail } from '@/services/threads'
import { useThreadInsights } from '@/stores/threadInsights'
import type { ThreadDetail, ThreadSource } from '@/types/thread'

// Reactive state
const threadDetail = ref<ThreadDetail | null>(null)
const isLoading = ref(false)
const error = ref<string | null>(null)
const activeResultId = ref<string | null>(null)
const activeSource = ref<ThreadSource | null>(null)

// Abort controller for canceling requests
let abortController: AbortController | null = null

export function useThreadDetail() {
    /**
     * Computed flag for whether thread view is active.
     * True when loading, has error, or has thread data.
     */
    const isThreadViewActive = computed(() => 
        isLoading.value || error.value !== null || threadDetail.value !== null
    )

    /**
     * Select a result and fetch its thread detail.
     */
    async function selectResult(
        resultId: string,
        source: ThreadSource
    ): Promise<void> {
        // Cancel any pending request
        if (abortController) {
            abortController.abort()
        }
        abortController = new AbortController()

        // Set active state
        activeResultId.value = resultId
        activeSource.value = source
        isLoading.value = true
        error.value = null

        try {
            const response = await fetchThreadDetail(
                source,
                resultId,
                100,
                abortController.signal
            )

            if (response.success && response.thread) {
                threadDetail.value = response.thread
            } else {
                error.value = response.error || 'Failed to load thread'
            }
        } catch (e) {
            if ((e as Error).name !== 'AbortError') {
                error.value = (e as Error).message || 'Failed to load thread'
            }
        } finally {
            isLoading.value = false
        }
    }

    /**
     * Close thread detail view and return to analysis.
     */
    function closeThreadView(): void {
        // Cancel any pending request
        if (abortController) {
            abortController.abort()
            abortController = null
        }

        // Clear thread state
        threadDetail.value = null
        activeResultId.value = null
        activeSource.value = null
        error.value = null

        // Reset insights store
        const insightsStore = useThreadInsights()
        insightsStore.reset()
    }

    /**
     * Retry loading the current thread.
     */
    async function retry(): Promise<void> {
        if (activeResultId.value && activeSource.value) {
            await selectResult(activeResultId.value, activeSource.value)
        }
    }

    return {
        // State (readonly)
        threadDetail: readonly(threadDetail),
        isLoading: readonly(isLoading),
        error: readonly(error),
        activeResultId: readonly(activeResultId),
        activeSource: readonly(activeSource),
        isThreadViewActive,

        // Actions
        selectResult,
        closeThreadView,
        retry,
    }
}
