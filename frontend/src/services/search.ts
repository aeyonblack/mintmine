/**
 * Search Service
 *
 * Domain-specific API layer for search operations.
 * Handles both standard and streaming search requests.
 */
import { post, streamPost, ENDPOINTS, USE_MOCK_DATA, STREAM_TIMEOUT_MS } from './api'
import type {
    UnifiedSearchRequest,
    UnifiedSearchResponse,
    SourceId,
} from '@/types/search'
import type { ApiError, SearchEvent } from '@/types/api'
import { generateMockResponse } from '@/mocks/searchMocks'

// =============================================================================
// Standard Search (Request/Response)
// =============================================================================

export async function search(
    request: UnifiedSearchRequest,
    signal?: AbortSignal
): Promise<UnifiedSearchResponse> {
    // Mock mode fallback
    if (USE_MOCK_DATA) {
        return generateMockResponse(request)
    }

    return post<UnifiedSearchResponse>(ENDPOINTS.search, request, {
        signal,
        timeout: STREAM_TIMEOUT_MS,
        retries: 1,
    })
}

// =============================================================================
// Streaming Search
// =============================================================================

export interface StreamSearchCallbacks {
    onSourceStart?: (source: string) => void
    onSourceComplete?: (source: string, count: number) => void
    onStatus?: (message: string) => void
    onResult?: (response: UnifiedSearchResponse) => void
    onError?: (error: ApiError) => void
}

export async function streamSearch(
    request: UnifiedSearchRequest,
    callbacks: StreamSearchCallbacks,
    signal?: AbortSignal
): Promise<UnifiedSearchResponse | null> {
    // Mock mode fallback
    if (USE_MOCK_DATA) {
        return simulateMockStream(request, callbacks)
    }

    let finalResult: UnifiedSearchResponse | null = null

    await streamPost(
        ENDPOINTS.searchStream,
        request,
        {
            onEvent: (event: SearchEvent) => {
                switch (event.type) {
                    case 'source_start':
                        if (event.source) {
                            callbacks.onSourceStart?.(event.source)
                        }
                        break

                    case 'source_complete':
                        if (event.source) {
                            callbacks.onSourceComplete?.(event.source, event.count ?? 0)
                        }
                        break

                    case 'status':
                    case 'processing':
                        if (event.message) {
                            callbacks.onStatus?.(event.message)
                        }
                        break

                    case 'result':
                        if (event.data) {
                            finalResult = event.data as UnifiedSearchResponse
                            callbacks.onResult?.(finalResult)
                        }
                        break

                    case 'error':
                        callbacks.onError?.({
                            code: 'STREAM_ERROR',
                            message: event.message || 'Stream error occurred',
                        })
                        break
                }
            },
            onError: callbacks.onError,
        },
        {
            signal,
            timeout: STREAM_TIMEOUT_MS,
            retries: 1,
        }
    )

    return finalResult
}

// =============================================================================
// Mock Stream Simulation
// =============================================================================

async function simulateMockStream(
    request: UnifiedSearchRequest,
    callbacks: StreamSearchCallbacks
): Promise<UnifiedSearchResponse> {
    const sources = request.sources
    const delay = (ms: number) => new Promise((r) => setTimeout(r, ms))

    callbacks.onStatus?.('Initializing search...')
    await delay(300)

    // Simulate source-by-source progress
    for (const source of sources) {
        callbacks.onSourceStart?.(source)
        await delay(800 + Math.random() * 400)
        callbacks.onSourceComplete?.(source, Math.floor(10 + Math.random() * 20))
    }

    callbacks.onStatus?.('Processing results...')
    await delay(500)

    const response = generateMockResponse(request)
    callbacks.onResult?.(response)

    return response
}

// =============================================================================
// Utility Exports
// =============================================================================

export async function getAvailableSources(): Promise<SourceId[]> {
    if (USE_MOCK_DATA) {
        return ['reddit', 'hackernews', 'producthunt', 'googleplay', 'appstore']
    }

    const result = await post<{ sources: SourceId[] }>(ENDPOINTS.searchSources, {})
    return result.sources
}
