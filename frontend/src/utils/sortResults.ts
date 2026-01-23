/**
 * Search Results Sorting Utilities
 * 
 * Clean, reusable comparator functions for sorting search results.
 * Follows strategy pattern for easy extension.
 */

import type { NormalizedResult } from '@/types/search'

// Sort option type matching the UI
export type SortOptionLabel = 'Most Relevant' | 'Newest' | 'Oldest' | 'Most Discussed'

// Comparator function type
type ResultComparator = (a: NormalizedResult, b: NormalizedResult) => number

/**
 * Sort by date (newest first)
 */
const sortByNewest: ResultComparator = (a, b) => {
    const dateA = new Date(a.date).getTime()
    const dateB = new Date(b.date).getTime()
    return dateB - dateA // Descending (newest first)
}

/**
 * Sort by date (oldest first)
 */
const sortByOldest: ResultComparator = (a, b) => {
    const dateA = new Date(a.date).getTime()
    const dateB = new Date(b.date).getTime()
    return dateA - dateB // Ascending (oldest first)
}

/**
 * Sort by discussion activity (most comments first)
 * Falls back to upvotes if comments are equal
 */
const sortByMostDiscussed: ResultComparator = (a, b) => {
    const commentsA = a.engagement?.comments ?? 0
    const commentsB = b.engagement?.comments ?? 0

    if (commentsB !== commentsA) {
        return commentsB - commentsA // Descending (most discussed first)
    }

    // Tie-breaker: use upvotes
    const upvotesA = a.engagement?.upvotes ?? 0
    const upvotesB = b.engagement?.upvotes ?? 0
    return upvotesB - upvotesA
}

/**
 * Map of sort options to their comparator functions
 * "Most Relevant" is not included because it uses the original backend order
 */
const sortComparators: Record<string, ResultComparator> = {
    'Newest': sortByNewest,
    'Oldest': sortByOldest,
    'Most Discussed': sortByMostDiscussed,
}

/**
 * Sort results based on the selected sort option
 * Returns a new array (does not mutate the original)
 * 
 * @param results - Array of search results to sort
 * @param sortOption - The selected sort option label
 * @returns Sorted array of results
 */
export function sortResults(
    results: NormalizedResult[],
    sortOption: SortOptionLabel | string
): NormalizedResult[] {
    // "Most Relevant" preserves original backend order
    if (sortOption === 'Most Relevant' || !sortComparators[sortOption]) {
        return results
    }

    // Create a shallow copy and sort
    const comparator = sortComparators[sortOption]
    return [...results].sort(comparator)
}

/**
 * Available sort options (for type-safe usage)
 */
export const SORT_OPTIONS: SortOptionLabel[] = [
    'Most Relevant',
    'Newest',
    'Oldest',
    'Most Discussed',
]
