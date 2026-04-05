/**
 * Mock data generators for Sources tab charts
 * Generates realistic source distribution and engagement data
 */

export interface SourceDistribution {
    id: string
    name: string
    count: number
    percentage: number
    avgEngagement: number
    color: string
}

export interface CommunityDistribution {
    id: string
    name: string
    count: number
    percentage: number
    avgEngagement: number
    color: string
}

export interface SubredditData {
    name: string
    count: number
    avgUpvotes: number
    avgComments: number
}

export interface RatingDistribution {
    rating: number
    count: number
    percentage: number
}

export interface EngagementBucket {
    range: string
    count: number
    minValue: number
    maxValue: number
}

// Source brand colors matching chart config
const sourceColors: Record<string, string> = {
    reddit: '#FF4500',
    hackernews: '#FF6600',
    producthunt: '#DA552F',
    appstore: '#0D96F6',
    googleplay: '#34A853',
}

/**
 * Generate source distribution data
 */
export function generateSourceDistribution(): SourceDistribution[] {
    const sources = [
        { id: 'reddit', name: 'Reddit', baseCount: 420 },
        { id: 'hackernews', name: 'Hacker News', baseCount: 180 },
        { id: 'producthunt', name: 'Product Hunt', baseCount: 95 },
        { id: 'appstore', name: 'App Store', baseCount: 210 },
        { id: 'googleplay', name: 'Google Play', baseCount: 165 },
    ]

    // Add some randomness
    const data = sources.map((source) => {
        const variance = Math.random() * 0.3 - 0.15 // ±15%
        const count = Math.round(source.baseCount * (1 + variance))
        return {
            id: source.id,
            name: source.name,
            count,
            percentage: 0, // Will calculate after
            avgEngagement: Math.round(50 + Math.random() * 50),
            color: sourceColors[source.id] ?? '#6b7280',
        }
    })

    // Calculate percentages
    const total = data.reduce((acc, s) => acc + s.count, 0)
    data.forEach((s) => {
        s.percentage = Math.round((s.count / total) * 100)
    })

    // Sort by count descending
    return data.sort((a, b) => b.count - a.count)
}

/**
 * Generate subreddit distribution data
 */
export function generateSubredditData(): SubredditData[] {
    const subreddits = [
        { name: 'r/startups', count: 85, avgUpvotes: 120, avgComments: 45 },
        { name: 'r/SaaS', count: 72, avgUpvotes: 89, avgComments: 32 },
        { name: 'r/productivity', count: 68, avgUpvotes: 245, avgComments: 78 },
        { name: 'r/Entrepreneur', count: 54, avgUpvotes: 156, avgComments: 41 },
        { name: 'r/webdev', count: 48, avgUpvotes: 78, avgComments: 28 },
        { name: 'r/programming', count: 42, avgUpvotes: 234, avgComments: 89 },
        { name: 'r/smallbusiness', count: 35, avgUpvotes: 67, avgComments: 23 },
        { name: 'r/freelance', count: 28, avgUpvotes: 45, avgComments: 18 },
    ]

    // Add variance
    return subreddits.map((s) => ({
        ...s,
        count: Math.round(s.count * (0.85 + Math.random() * 0.3)),
        avgUpvotes: Math.round(s.avgUpvotes * (0.8 + Math.random() * 0.4)),
        avgComments: Math.round(s.avgComments * (0.8 + Math.random() * 0.4)),
    }))
}

/**
 * Generate app store rating distribution
 */
export function generateAppStoreRatings(): RatingDistribution[] {
    const ratings = [
        { rating: 1, baseCount: 42 },
        { rating: 2, baseCount: 35 },
        { rating: 3, baseCount: 58 },
        { rating: 4, baseCount: 105 },
        { rating: 5, baseCount: 145 },
    ]

    const data = ratings.map((r) => ({
        rating: r.rating,
        count: Math.round(r.baseCount * (0.8 + Math.random() * 0.4)),
        percentage: 0,
    }))

    const total = data.reduce((acc, r) => acc + r.count, 0)
    data.forEach((r) => {
        r.percentage = Math.round((r.count / total) * 100)
    })

    return data
}

/**
 * Generate Google Play rating distribution
 */
export function generateGooglePlayRatings(): RatingDistribution[] {
    const ratings = [
        { rating: 1, baseCount: 38 },
        { rating: 2, baseCount: 42 },
        { rating: 3, baseCount: 72 },
        { rating: 4, baseCount: 88 },
        { rating: 5, baseCount: 125 },
    ]

    const data = ratings.map((r) => ({
        rating: r.rating,
        count: Math.round(r.baseCount * (0.8 + Math.random() * 0.4)),
        percentage: 0,
    }))

    const total = data.reduce((acc, r) => acc + r.count, 0)
    data.forEach((r) => {
        r.percentage = Math.round((r.count / total) * 100)
    })

    return data
}

/**
 * Generate combined rating distribution (legacy support)
 */
export function generateRatingDistribution(): RatingDistribution[] {
    return generateAppStoreRatings()
}

/**
 * Generate engagement histogram data
 */
export function generateEngagementHistogram(): EngagementBucket[] {
    return [
        { range: '0-10', count: 145, minValue: 0, maxValue: 10 },
        { range: '11-50', count: 234, minValue: 11, maxValue: 50 },
        { range: '51-100', count: 187, minValue: 51, maxValue: 100 },
        { range: '101-500', count: 98, minValue: 101, maxValue: 500 },
        { range: '500+', count: 42, minValue: 500, maxValue: 10000 },
    ].map((bucket) => ({
        ...bucket,
        count: Math.round(bucket.count * (0.8 + Math.random() * 0.4)),
    }))
}

/**
 * Calculate total results from source distribution
 */
export function calculateSourceTotals(sources: SourceDistribution[]) {
    const total = sources.reduce((acc, s) => acc + s.count, 0)
    const avgEngagement = sources.length > 0
        ? Math.round(sources.reduce((acc, s) => acc + s.avgEngagement, 0) / sources.length)
        : 0
    const topSource = sources[0] ?? null

    return { total, avgEngagement, topSource }
}
