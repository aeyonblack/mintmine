/**
 * API Client
 *
 * Base HTTP client with error handling, timeout, and SSE streaming support.
 */
import { API_BASE_URL, DEFAULT_TIMEOUT_MS } from './config'
import type { ApiError, SearchEvent, RequestOptions } from '@/types/api'
import { createApiError } from '@/types/api'
import { supabase } from '@/services/supabase'

// =============================================================================
// Core Request Methods
// =============================================================================

export async function get<T>(
    path: string,
    options: RequestOptions = {}
): Promise<T> {
    const { timeout = DEFAULT_TIMEOUT_MS, signal, headers = {} } = options
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)

    try {
        const requestHeaders = await buildHeaders(headers)
        const response = await fetch(`${API_BASE_URL}${path}`, {
            method: 'GET',
            headers: requestHeaders,
            signal: signal || controller.signal,
        })

        clearTimeout(timeoutId)

        if (!response.ok) {
            throw await parseErrorResponse(response)
        }

        return await response.json()
    } catch (error) {
        clearTimeout(timeoutId)
        throw normalizeError(error)
    }
}

export async function post<T>(
    path: string,
    body: unknown,
    options: RequestOptions = {}
): Promise<T> {
    const { timeout = DEFAULT_TIMEOUT_MS, signal, headers = {} } = options
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)

    try {
        const requestHeaders = await buildHeaders(headers)
        const response = await fetch(`${API_BASE_URL}${path}`, {
            method: 'POST',
            headers: requestHeaders,
            body: JSON.stringify(body),
            signal: signal || controller.signal,
        })

        clearTimeout(timeoutId)

        if (!response.ok) {
            throw await parseErrorResponse(response)
        }

        return await response.json()
    } catch (error) {
        clearTimeout(timeoutId)
        throw normalizeError(error)
    }
}

export async function put<T>(
    path: string,
    body: unknown,
    options: RequestOptions = {}
): Promise<T> {
    const { timeout = DEFAULT_TIMEOUT_MS, signal, headers = {} } = options
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)

    try {
        const requestHeaders = await buildHeaders(headers)
        const response = await fetch(`${API_BASE_URL}${path}`, {
            method: 'PUT',
            headers: requestHeaders,
            body: JSON.stringify(body),
            signal: signal || controller.signal,
        })

        clearTimeout(timeoutId)

        if (!response.ok) {
            throw await parseErrorResponse(response)
        }

        return await response.json()
    } catch (error) {
        clearTimeout(timeoutId)
        throw normalizeError(error)
    }
}

export async function del(
    path: string,
    options: RequestOptions = {}
): Promise<void> {
    const { timeout = DEFAULT_TIMEOUT_MS, signal, headers = {} } = options
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)

    try {
        const requestHeaders = await buildHeaders(headers)
        const response = await fetch(`${API_BASE_URL}${path}`, {
            method: 'DELETE',
            headers: requestHeaders,
            signal: signal || controller.signal,
        })

        clearTimeout(timeoutId)

        if (!response.ok) {
            throw await parseErrorResponse(response)
        }
    } catch (error) {
        clearTimeout(timeoutId)
        throw normalizeError(error)
    }
}

export async function patch<T>(
    path: string,
    body: unknown,
    options: RequestOptions = {}
): Promise<T> {
    const { timeout = DEFAULT_TIMEOUT_MS, signal, headers = {} } = options
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)

    try {
        const requestHeaders = await buildHeaders(headers)
        const response = await fetch(`${API_BASE_URL}${path}`, {
            method: 'PATCH',
            headers: requestHeaders,
            body: JSON.stringify(body),
            signal: signal || controller.signal,
        })

        clearTimeout(timeoutId)

        if (!response.ok) {
            throw await parseErrorResponse(response)
        }

        return await response.json()
    } catch (error) {
        clearTimeout(timeoutId)
        throw normalizeError(error)
    }
}

// =============================================================================
// Streaming Support
// =============================================================================

export interface StreamCallbacks {
    onEvent: (event: SearchEvent) => void
    onError?: (error: ApiError) => void
    onComplete?: () => void
}

export async function streamPost(
    path: string,
    body: unknown,
    callbacks: StreamCallbacks,
    options: RequestOptions = {}
): Promise<void> {
    const { signal, headers = {} } = options

    try {
        const requestHeaders = await buildHeaders(headers)
        const response = await fetch(`${API_BASE_URL}${path}`, {
            method: 'POST',
            headers: requestHeaders,
            body: JSON.stringify(body),
            signal,
        })

        if (!response.ok) {
            throw await parseErrorResponse(response)
        }

        if (!response.body) {
            throw createApiError('STREAM_ERROR', 'Response body is null')
        }

        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let buffer = ''

        while (true) {
            const { done, value } = await reader.read()

            if (done) {
                break
            }

            buffer += decoder.decode(value, { stream: true })

            // Parse SSE events (data: {...}\n\n)
            const lines = buffer.split('\n\n')
            buffer = lines.pop() || ''

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    try {
                        const json = line.slice(6)
                        const event = JSON.parse(json) as SearchEvent
                        callbacks.onEvent(event)
                    } catch {
                        // Skip malformed events
                    }
                }
            }
        }

        callbacks.onComplete?.()
    } catch (error) {
        const apiError = normalizeError(error)
        callbacks.onError?.(apiError)
        throw apiError
    }
}

// =============================================================================
// Error Handling
// =============================================================================

async function buildHeaders(headers: Record<string, string> = {}): Promise<Record<string, string>> {
    const output: Record<string, string> = {
        'Content-Type': 'application/json',
        ...headers,
    }

    const { data } = await supabase.auth.getSession()
    const accessToken = data.session?.access_token
    if (accessToken) {
        output.Authorization = `Bearer ${accessToken}`
    }

    return output
}

async function parseErrorResponse(response: Response): Promise<ApiError> {
    try {
        const body = await response.json()
        return createApiError(
            body.code || `HTTP_${response.status}`,
            body.message || body.detail || response.statusText,
            body
        )
    } catch {
        return createApiError(
            `HTTP_${response.status}`,
            response.statusText || 'Request failed'
        )
    }
}

function normalizeError(error: unknown): ApiError {
    if (error instanceof DOMException && error.name === 'AbortError') {
        return createApiError('ABORTED', 'Request was cancelled')
    }

    if (error instanceof TypeError) {
        return createApiError('NETWORK_ERROR', 'Network error - please check your connection')
    }

    if (typeof error === 'object' && error !== null && 'code' in error) {
        return error as ApiError
    }

    return createApiError('UNKNOWN_ERROR', String(error))
}
