/**
 * Search Domain Types
 *
 * TypeScript interfaces matching backend Pydantic models.
 * These types define the contract between frontend and backend.
 */

// =============================================================================
// Core Types
// =============================================================================

export type SourceId = 'reddit' | 'hackernews' | 'producthunt' | 'googleplay' | 'appstore'

export type ResultType = 'post' | 'comment' | 'review' | 'story' | 'product'

export type TimeRange = 'day' | 'week' | 'month' | '3months' | '6months' | 'year' | 'all'

export type SearchReach = 'quick' | 'standard' | 'deep'

export type SortOption = 'relevance' | 'date' | 'engagement'

export type SearchMode = 'keyword' | 'conversation' | 'review_mining'

export type SearchProfile = 'balanced' | 'competitor_spy' | 'problem_hunter'

export type Sentiment = 'positive' | 'neutral' | 'negative'

// =============================================================================
// Result Types
// =============================================================================

export interface Engagement {
    upvotes: number
    comments: number
    score?: number // Signal strength (0-100) from analytics enrichment
}

export interface NormalizedResult {
    id: string
    source: string
    source_id: string
    result_type: ResultType
    title: string
    content: string
    url?: string
    author: string
    date: string // ISO date string
    engagement: Engagement
    metadata: Record<string, unknown> & {
        sentiment?: Sentiment // Added by analytics enrichment pipeline
    }
}

export interface SourceMetadata {
    source: string
    success: boolean
    fetched_count: number
    final_count: number
    error?: string
    timing_ms: number
}

// =============================================================================
// Request / Response Types
// =============================================================================

export interface SearchFilters {
    subreddits?: string[]
    time_range?: TimeRange
    sort?: SortOption
    limit_per_source?: number
    result_limit?: number
}

export interface UnifiedSearchRequest {
    query: string
    sources: SourceId[]
    mode?: SearchMode
    profile?: SearchProfile
    targets?: Record<string, string>
    filters?: SearchFilters
}

export interface UnifiedSearchResponse {
    success: boolean
    query: string
    total_results: number
    results: NormalizedResult[]
    sources_queried: string[]
    source_breakdown: SourceMetadata[]
    timing_ms: number
    message?: string
}

// =============================================================================
// App Lookup Types (for App Store/Google Play flow)
// =============================================================================

export interface AppMetadata {
    id: string
    title: string
    developer: string
    icon: string
    source: 'googleplay' | 'appstore'
    score: number
    ratings_count: number
}
