/**
 * useApiState Composable
 *
 * Generic reactive state wrapper for async operations.
 * Provides loading, error, and data states with execute helper.
 */
import { ref, computed, type Ref, type ComputedRef } from 'vue'
import type { ApiError, AsyncStatus } from '@/types/api'

export interface UseApiStateReturn<T> {
    data: Ref<T | null>
    error: Ref<ApiError | null>
    status: Ref<AsyncStatus>
    isIdle: ComputedRef<boolean>
    isLoading: ComputedRef<boolean>
    isSuccess: ComputedRef<boolean>
    isError: ComputedRef<boolean>
    execute: (fn: () => Promise<T>) => Promise<T | null>
    reset: () => void
}

export function useApiState<T>(): UseApiStateReturn<T> {
    const data = ref<T | null>(null) as Ref<T | null>
    const error = ref<ApiError | null>(null)
    const status = ref<AsyncStatus>('idle')

    const isIdle = computed(() => status.value === 'idle')
    const isLoading = computed(() => status.value === 'loading')
    const isSuccess = computed(() => status.value === 'success')
    const isError = computed(() => status.value === 'error')

    async function execute(fn: () => Promise<T>): Promise<T | null> {
        status.value = 'loading'
        error.value = null

        try {
            const result = await fn()
            data.value = result
            status.value = 'success'
            return result
        } catch (e) {
            error.value = e as ApiError
            status.value = 'error'
            return null
        }
    }

    function reset() {
        data.value = null
        error.value = null
        status.value = 'idle'
    }

    return {
        data,
        error,
        status,
        isIdle,
        isLoading,
        isSuccess,
        isError,
        execute,
        reset,
    }
}
