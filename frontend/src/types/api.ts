/**
 * Generic API Types
 *
 * Types for API infrastructure: errors, async state, streaming events.
 */

// =============================================================================
// Error Types
// =============================================================================

export interface ApiError {
    code: string
    message: string
    details?: Record<string, unknown>
}

export function isApiError(error: unknown): error is ApiError {
    return (
        typeof error === 'object' &&
        error !== null &&
        'code' in error &&
        'message' in error
    )
}

export function createApiError(
    code: string,
    message: string,
    details?: Record<string, unknown>
): ApiError {
    return { code, message, details }
}

// =============================================================================
// Async State
// =============================================================================

export type AsyncStatus = 'idle' | 'loading' | 'success' | 'error'

export interface AsyncState<T> {
    status: AsyncStatus
    data: T | null
    error: ApiError | null
}

export function createIdleState<T>(): AsyncState<T> {
    return { status: 'idle', data: null, error: null }
}

export function createLoadingState<T>(): AsyncState<T> {
    return { status: 'loading', data: null, error: null }
}

export function createSuccessState<T>(data: T): AsyncState<T> {
    return { status: 'success', data, error: null }
}

export function createErrorState<T>(error: ApiError): AsyncState<T> {
    return { status: 'error', data: null, error }
}

// =============================================================================
// Streaming Event Types
// =============================================================================

export type SearchEventType =
    | 'status'
    | 'source_start'
    | 'source_complete'
    | 'processing'
    | 'result'
    | 'error'

export interface SearchEvent {
    type: SearchEventType
    source?: string
    message?: string
    count?: number
    data?: unknown
}

// =============================================================================
// Request Options
// =============================================================================

export interface RequestOptions {
    timeout?: number
    signal?: AbortSignal
    headers?: Record<string, string>
    retries?: number
}
