/**
 * Tests for useResultsFilter composable
 * Validates filter composition and edge case handling
 */

import { describe, it, expect } from 'vitest'
import { ref } from 'vue'
import {
  filterByDateRange,
  filterBySentiments,
  filterBySubreddits,
  applyFilters,
  useResultsFilter,
} from '../useResultsFilter'
import type { NormalizedResult, Sentiment } from '@/types/search'
import type { DateRange } from '@/stores/canvasFilters'

// ============================================================================
// Test Data Factories
// ============================================================================

function createMockResult(overrides: Partial<NormalizedResult> = {}): NormalizedResult {
  return {
    id: 'test-1',
    source: 'reddit',
    source_id: '123',
    result_type: 'post',
    title: 'Test Post',
    content: 'Test content',
    url: 'https://example.com',
    author: 'testuser',
    date: '2024-01-15T12:00:00Z',
    engagement: {
      upvotes: 10,
      comments: 5,
      score: 75,
    },
    metadata: {
      sentiment: 'neutral' as Sentiment,
    },
    ...overrides,
  }
}

// ============================================================================
// Date Range Filter Tests
// ============================================================================

describe('filterByDateRange', () => {
  it('returns all results when dateRange is null', () => {
    const results = [
      createMockResult({ date: '2024-01-10T12:00:00Z' }),
      createMockResult({ date: '2024-01-20T12:00:00Z' }),
    ]

    const filtered = filterByDateRange(results, null)

    expect(filtered).toEqual(results)
    expect(filtered.length).toBe(2)
  })

  it('filters results within date range (inclusive)', () => {
    const results = [
      createMockResult({ id: '1', date: '2024-01-10T12:00:00Z' }),
      createMockResult({ id: '2', date: '2024-01-15T12:00:00Z' }),
      createMockResult({ id: '3', date: '2024-01-20T12:00:00Z' }),
      createMockResult({ id: '4', date: '2024-01-25T12:00:00Z' }),
    ]

    const dateRange: DateRange = {
      start: new Date('2024-01-15T00:00:00Z'),
      end: new Date('2024-01-20T23:59:59Z'),
    }

    const filtered = filterByDateRange(results, dateRange)

    expect(filtered.length).toBe(2)
    expect(filtered[0]?.id).toBe('2')
    expect(filtered[1]?.id).toBe('3')
  })

  it('includes results on boundary dates', () => {
    const results = [
      createMockResult({ id: '1', date: '2024-01-15T00:00:00Z' }), // Start boundary
      createMockResult({ id: '2', date: '2024-01-20T23:59:59Z' }), // End boundary
    ]

    const dateRange: DateRange = {
      start: new Date('2024-01-15T00:00:00Z'),
      end: new Date('2024-01-20T23:59:59Z'),
    }

    const filtered = filterByDateRange(results, dateRange)

    expect(filtered.length).toBe(2)
  })

  it('returns empty array when no results match date range', () => {
    const results = [
      createMockResult({ date: '2024-01-10T12:00:00Z' }),
      createMockResult({ date: '2024-01-11T12:00:00Z' }),
    ]

    const dateRange: DateRange = {
      start: new Date('2024-01-20T00:00:00Z'),
      end: new Date('2024-01-25T23:59:59Z'),
    }

    const filtered = filterByDateRange(results, dateRange)

    expect(filtered.length).toBe(0)
  })

  it('handles empty results array', () => {
    const results: NormalizedResult[] = []
    const dateRange: DateRange = {
      start: new Date('2024-01-15T00:00:00Z'),
      end: new Date('2024-01-20T23:59:59Z'),
    }

    const filtered = filterByDateRange(results, dateRange)

    expect(filtered).toEqual([])
  })
})

// ============================================================================
// Sentiment Filter Tests
// ============================================================================

describe('filterBySentiments', () => {
  it('returns all results when sentiments array is empty', () => {
    const results = [
      createMockResult({ metadata: { sentiment: 'positive' } }),
      createMockResult({ metadata: { sentiment: 'neutral' } }),
      createMockResult({ metadata: { sentiment: 'negative' } }),
    ]

    const filtered = filterBySentiments(results, [])

    expect(filtered).toEqual(results)
    expect(filtered.length).toBe(3)
  })

  it('filters results by single sentiment', () => {
    const results = [
      createMockResult({ id: '1', metadata: { sentiment: 'positive' } }),
      createMockResult({ id: '2', metadata: { sentiment: 'neutral' } }),
      createMockResult({ id: '3', metadata: { sentiment: 'negative' } }),
      createMockResult({ id: '4', metadata: { sentiment: 'positive' } }),
    ]

    const filtered = filterBySentiments(results, ['positive'])

    expect(filtered.length).toBe(2)
    expect(filtered[0]?.id).toBe('1')
    expect(filtered[1]?.id).toBe('4')
  })

  it('filters results by multiple sentiments', () => {
    const results = [
      createMockResult({ id: '1', metadata: { sentiment: 'positive' } }),
      createMockResult({ id: '2', metadata: { sentiment: 'neutral' } }),
      createMockResult({ id: '3', metadata: { sentiment: 'negative' } }),
    ]

    const filtered = filterBySentiments(results, ['positive', 'negative'])

    expect(filtered.length).toBe(2)
    expect(filtered[0]?.id).toBe('1')
    expect(filtered[1]?.id).toBe('3')
  })

  it('defaults to neutral for results without sentiment', () => {
    const results = [
      createMockResult({ id: '1', metadata: {} }), // No sentiment
      createMockResult({ id: '2', metadata: { sentiment: 'neutral' } }),
    ]

    const filtered = filterBySentiments(results, ['neutral'])

    expect(filtered.length).toBe(2)
    expect(filtered[0]?.id).toBe('1') // Treated as neutral
    expect(filtered[1]?.id).toBe('2')
  })

  it('handles empty results array', () => {
    const results: NormalizedResult[] = []
    const filtered = filterBySentiments(results, ['positive'])

    expect(filtered).toEqual([])
  })

  it('returns empty array when no results match sentiments', () => {
    const results = [
      createMockResult({ metadata: { sentiment: 'neutral' } }),
      createMockResult({ metadata: { sentiment: 'neutral' } }),
    ]

    const filtered = filterBySentiments(results, ['positive', 'negative'])

    expect(filtered.length).toBe(0)
  })
})

// ============================================================================
// Subreddit Filter Tests
// ============================================================================

describe('filterBySubreddits', () => {
  it('returns all results when subreddit filters are empty', () => {
    const results = [
      createMockResult({ id: '1', source: 'reddit', metadata: { subreddit: 'saas' } }),
      createMockResult({ id: '2', source: 'hackernews', metadata: {} }),
    ]

    const filtered = filterBySubreddits(results, [])

    expect(filtered).toEqual(results)
  })

  it('filters only reddit results and preserves other sources', () => {
    const results = [
      createMockResult({ id: '1', source: 'reddit', metadata: { subreddit: 'saas' } }),
      createMockResult({ id: '2', source: 'reddit', metadata: { subreddit: 'startups' } }),
      createMockResult({ id: '3', source: 'producthunt', metadata: {} }),
    ]

    const filtered = filterBySubreddits(results, ['r/saas'])

    expect(filtered.map((result) => result.id)).toEqual(['1', '3'])
  })

  it('normalizes subreddit keys before matching', () => {
    const results = [
      createMockResult({ id: '1', source: 'reddit', metadata: { subreddit: 'SaaS' } }),
      createMockResult({ id: '2', source: 'reddit', metadata: { subreddit: 'startups' } }),
    ]

    const filtered = filterBySubreddits(results, ['saas'])

    expect(filtered.map((result) => result.id)).toEqual(['1'])
  })
})

// ============================================================================
// Composite Filter Tests (applyFilters)
// ============================================================================

describe('applyFilters', () => {
  it('applies no filters when all filter values are empty/null', () => {
    const results = [
      createMockResult({ id: '1' }),
      createMockResult({ id: '2' }),
      createMockResult({ id: '3' }),
    ]

    const filtered = applyFilters(results, {
      dateRange: null,
      sentiments: [],
      sources: [],
      subreddits: [],
      appStoreRatings: [],
      googlePlayRatings: [],
      engagementRange: null,
    })

    expect(filtered).toEqual(results)
    expect(filtered.length).toBe(3)
  })

  it('applies only date range filter', () => {
    const results = [
      createMockResult({ id: '1', date: '2024-01-10T12:00:00Z' }),
      createMockResult({ id: '2', date: '2024-01-15T12:00:00Z' }),
      createMockResult({ id: '3', date: '2024-01-20T12:00:00Z' }),
    ]

    const filtered = applyFilters(results, {
      dateRange: {
        start: new Date('2024-01-15T00:00:00Z'),
        end: new Date('2024-01-20T23:59:59Z'),
      },
      sentiments: [],
      sources: [],
      subreddits: [],
      appStoreRatings: [],
      googlePlayRatings: [],
      engagementRange: null,
    })

    expect(filtered.length).toBe(2)
    expect(filtered[0]?.id).toBe('2')
    expect(filtered[1]?.id).toBe('3')
  })

  it('applies only sentiment filter', () => {
    const results = [
      createMockResult({ id: '1', metadata: { sentiment: 'positive' } }),
      createMockResult({ id: '2', metadata: { sentiment: 'neutral' } }),
      createMockResult({ id: '3', metadata: { sentiment: 'negative' } }),
    ]

    const filtered = applyFilters(results, {
      dateRange: null,
      sentiments: ['positive', 'negative'],
      sources: [],
      subreddits: [],
      appStoreRatings: [],
      googlePlayRatings: [],
      engagementRange: null,
    })

    expect(filtered.length).toBe(2)
    expect(filtered[0]?.id).toBe('1')
    expect(filtered[1]?.id).toBe('3')
  })

  it('composes filters: date range AND sentiment', () => {
    const results = [
      createMockResult({
        id: '1',
        date: '2024-01-10T12:00:00Z',
        metadata: { sentiment: 'positive' },
      }),
      createMockResult({
        id: '2',
        date: '2024-01-15T12:00:00Z',
        metadata: { sentiment: 'positive' },
      }),
      createMockResult({
        id: '3',
        date: '2024-01-15T12:00:00Z',
        metadata: { sentiment: 'neutral' },
      }),
      createMockResult({
        id: '4',
        date: '2024-01-20T12:00:00Z',
        metadata: { sentiment: 'negative' },
      }),
    ]

    const filtered = applyFilters(results, {
      dateRange: {
        start: new Date('2024-01-15T00:00:00Z'),
        end: new Date('2024-01-20T23:59:59Z'),
      },
      sentiments: ['positive', 'negative'],
      sources: [],
      subreddits: [],
      appStoreRatings: [],
      googlePlayRatings: [],
      engagementRange: null,
    })

    // Should only include results that match BOTH filters
    expect(filtered.length).toBe(2)
    expect(filtered[0]?.id).toBe('2') // In date range AND positive
    expect(filtered[1]?.id).toBe('4') // In date range AND negative
  })

  it('returns empty array when composed filters match nothing', () => {
    const results = [
      createMockResult({
        id: '1',
        date: '2024-01-10T12:00:00Z',
        metadata: { sentiment: 'positive' },
      }),
      createMockResult({
        id: '2',
        date: '2024-01-25T12:00:00Z',
        metadata: { sentiment: 'neutral' },
      }),
    ]

    const filtered = applyFilters(results, {
      dateRange: {
        start: new Date('2024-01-15T00:00:00Z'),
        end: new Date('2024-01-20T23:59:59Z'),
      },
      sentiments: ['positive'], // None of the results in range are positive
      sources: [],
      subreddits: [],
      appStoreRatings: [],
      googlePlayRatings: [],
      engagementRange: null,
    })

    expect(filtered.length).toBe(0)
  })

  it('handles empty input array', () => {
    const filtered = applyFilters([], {
      dateRange: {
        start: new Date('2024-01-15T00:00:00Z'),
        end: new Date('2024-01-20T23:59:59Z'),
      },
      sentiments: ['positive'],
      sources: [],
      subreddits: [],
      appStoreRatings: [],
      googlePlayRatings: [],
      engagementRange: null,
    })

    expect(filtered).toEqual([])
  })

  it('maintains filter order: date first, then sentiment', () => {
    // This test verifies that filters are applied in the expected order
    const results = [
      createMockResult({
        id: '1',
        date: '2024-01-15T12:00:00Z',
        metadata: { sentiment: 'positive' },
      }),
    ]

    const filtered = applyFilters(results, {
      dateRange: {
        start: new Date('2024-01-15T00:00:00Z'),
        end: new Date('2024-01-20T23:59:59Z'),
      },
      sentiments: ['positive'],
      sources: [],
      subreddits: [],
      appStoreRatings: [],
      googlePlayRatings: [],
      engagementRange: null,
    })

    expect(filtered.length).toBe(1)
    expect(filtered[0]?.id).toBe('1')
  })

  it('applies subreddit filtering inside the composed pipeline', () => {
    const results = [
      createMockResult({ id: '1', source: 'reddit', metadata: { subreddit: 'saas' } }),
      createMockResult({ id: '2', source: 'reddit', metadata: { subreddit: 'startups' } }),
      createMockResult({ id: '3', source: 'hackernews', metadata: {} }),
    ]

    const filtered = applyFilters(results, {
      dateRange: null,
      sentiments: [],
      sources: [],
      subreddits: ['r/saas'],
      appStoreRatings: [],
      googlePlayRatings: [],
      engagementRange: null,
    })

    expect(filtered.map((result) => result.id)).toEqual(['1', '3'])
  })
})

describe('useResultsFilter active metadata', () => {
  it('exposes normalized subreddit pills and counts', () => {
    const { activeFilters, filterCount } = useResultsFilter({
      results: ref([
        createMockResult({ id: '1', source: 'reddit', metadata: { subreddit: 'saas' } }),
      ]),
      dateRange: ref(null),
      sentiments: ref([]),
      sources: ref([]),
      subreddits: ref(['r/SaaS']),
      appStoreRatings: ref([]),
      googlePlayRatings: ref([]),
      engagementRange: ref(null),
      keywordWords: ref([]),
    })

    expect(activeFilters.value).toContainEqual({
      type: 'subreddit',
      label: 'r/saas',
    })
    expect(filterCount.value).toBe(1)
  })
})
