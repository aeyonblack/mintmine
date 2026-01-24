/**
 * Apps Service
 *
 * API layer for app store search operations.
 * Used in the "Search -> Select -> Scrape" workflow.
 */
import { get, ENDPOINTS } from './api'
import type { AppMetadata } from '@/types/search'

// =============================================================================
// Types
// =============================================================================

export interface AppSearchParams {
    query: string
    sources?: ('googleplay' | 'appstore')[]
    limit?: number
}

// =============================================================================
// API Functions
// =============================================================================

/**
 * Search for apps across Google Play and App Store.
 * Returns app metadata for user selection in the App Selector Modal.
 */
export async function searchApps(
    params: AppSearchParams,
    signal?: AbortSignal
): Promise<AppMetadata[]> {
    const { query, sources = ['googleplay', 'appstore'], limit = 5 } = params

    // Build query string
    const searchParams = new URLSearchParams()
    searchParams.set('query', query)
    searchParams.set('limit', String(limit))
    sources.forEach(source => searchParams.append('sources', source))

    const path = `${ENDPOINTS.appsSearch}?${searchParams.toString()}`

    return get<AppMetadata[]>(path, { signal })
}
