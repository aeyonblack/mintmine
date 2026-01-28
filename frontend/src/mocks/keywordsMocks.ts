/**
 * Keywords Tab Mock Data Generators
 * 
 * Generates keyword analytics data including:
 * - Keyword frequency and relevance scores
 * - Feature request clusters
 * - Pain point themes with severity
 */

export interface TimelinePoint {
    date: string
    count: number
}

export interface Keyword {
    id: string
    word: string
    count: number  // Document frequency: unique documents containing keyword
    relevance: number // 0-100 relevance score
    trend: 'up' | 'down' | 'stable'
    category: 'feature' | 'pain' | 'general' | 'competitor'
    total_occurrences?: number  // Total mentions across all documents (for tooltip)
    timeline?: TimelinePoint[]  // Weekly trend data
}

export interface FeatureRequest {
    id: string
    title: string
    count: number
    growth: number // percentage change
    category?: string // feature category for grouping
    examples: string[]
}

export interface PainPoint {
    id: string
    theme: string
    severity: 'high' | 'medium' | 'low'
    count: number
    sentiment: number // -100 to 0 (negative sentiment score)
}

/**
 * Generate keyword distribution with frequency and relevance
 */
export function generateKeywords(): Keyword[] {
    const keywords: Array<Omit<Keyword, 'count' | 'relevance'>> = [
        { id: 'pricing', word: 'pricing', trend: 'up', category: 'pain' },
        { id: 'mobile', word: 'mobile app', trend: 'up', category: 'feature' },
        { id: 'integration', word: 'integrations', trend: 'stable', category: 'feature' },
        { id: 'slow', word: 'slow', trend: 'down', category: 'pain' },
        { id: 'ui', word: 'UI/UX', trend: 'up', category: 'general' },
        { id: 'api', word: 'API', trend: 'stable', category: 'feature' },
        { id: 'onboarding', word: 'onboarding', trend: 'up', category: 'pain' },
        { id: 'support', word: 'support', trend: 'stable', category: 'general' },
        { id: 'dark-mode', word: 'dark mode', trend: 'up', category: 'feature' },
        { id: 'export', word: 'export', trend: 'stable', category: 'feature' },
        { id: 'notification', word: 'notifications', trend: 'down', category: 'feature' },
        { id: 'competitor', word: 'alternative', trend: 'up', category: 'competitor' },
        { id: 'buggy', word: 'buggy', trend: 'down', category: 'pain' },
        { id: 'expensive', word: 'expensive', trend: 'up', category: 'pain' },
        { id: 'automation', word: 'automation', trend: 'up', category: 'feature' },
    ]

    return keywords.map((k) => ({
        ...k,
        count: Math.floor(Math.random() * 150) + 20,
        relevance: Math.floor(Math.random() * 40) + 60, // 60-100
    }))
}

/**
 * Generate feature request clusters
 */
export function generateFeatureRequests(): FeatureRequest[] {
    return [
        {
            id: 'dark-mode',
            title: 'Dark mode support',
            category: 'UI & Design',
            count: Math.floor(Math.random() * 50) + 80,
            growth: Math.floor(Math.random() * 30) + 10,
            examples: ['Add dark theme option', 'Eye strain from bright UI', 'Dark mode please!'],
        },
        {
            id: 'mobile-app',
            title: 'Mobile app improvements',
            category: 'Platform',
            count: Math.floor(Math.random() * 40) + 60,
            growth: Math.floor(Math.random() * 25) + 5,
            examples: ['Need iOS app', 'Android app is buggy', 'Mobile experience lacking'],
        },
        {
            id: 'integrations',
            title: 'More integrations',
            category: 'Connectivity',
            count: Math.floor(Math.random() * 35) + 50,
            growth: Math.floor(Math.random() * 20) + 0,
            examples: ['Slack integration', 'Zapier support', 'Connect with Google'],
        },
        {
            id: 'api-access',
            title: 'API access',
            category: 'Connectivity',
            count: Math.floor(Math.random() * 30) + 40,
            growth: Math.floor(Math.random() * 15) + 5,
            examples: ['Need public API', 'Webhooks support', 'Developer API docs'],
        },
        {
            id: 'offline',
            title: 'Offline mode',
            category: 'Platform',
            count: Math.floor(Math.random() * 25) + 30,
            growth: Math.floor(Math.random() * 10) - 5,
            examples: ['Work without internet', 'Offline sync', 'Local storage'],
        },
        {
            id: 'export-data',
            title: 'Export capabilities',
            category: 'Data',
            count: Math.floor(Math.random() * 28) + 35,
            growth: Math.floor(Math.random() * 12) + 3,
            examples: ['Export to CSV', 'PDF reports', 'Bulk export'],
        },
        {
            id: 'notifications',
            title: 'Better notifications',
            category: 'Features',
            count: Math.floor(Math.random() * 32) + 38,
            growth: Math.floor(Math.random() * 8) - 2,
            examples: ['Push notifications', 'Email alerts', 'Custom notification rules'],
        },
        {
            id: 'automation',
            title: 'Workflow automation',
            category: 'Features',
            count: Math.floor(Math.random() * 38) + 55,
            growth: Math.floor(Math.random() * 22) + 8,
            examples: ['Auto-tag', 'Scheduled tasks', 'Rule-based actions'],
        },
    ]
}

/**
 * Generate pain point themes with severity
 */
export function generatePainPoints(): PainPoint[] {
    return [
        {
            id: 'pricing',
            theme: 'Pricing concerns',
            severity: 'high',
            count: Math.floor(Math.random() * 50) + 70,
            sentiment: -Math.floor(Math.random() * 30) - 60,
        },
        {
            id: 'performance',
            theme: 'Slow performance',
            severity: 'high',
            count: Math.floor(Math.random() * 40) + 50,
            sentiment: -Math.floor(Math.random() * 25) - 55,
        },
        {
            id: 'onboarding',
            theme: 'Difficult onboarding',
            severity: 'medium',
            count: Math.floor(Math.random() * 35) + 40,
            sentiment: -Math.floor(Math.random() * 20) - 40,
        },
        {
            id: 'bugs',
            theme: 'Frequent bugs',
            severity: 'medium',
            count: Math.floor(Math.random() * 30) + 30,
            sentiment: -Math.floor(Math.random() * 25) - 45,
        },
        {
            id: 'support',
            theme: 'Poor support response',
            severity: 'low',
            count: Math.floor(Math.random() * 20) + 20,
            sentiment: -Math.floor(Math.random() * 15) - 30,
        },
    ]
}

/**
 * Calculate keyword totals
 */
export function calculateKeywordTotals(keywords: Keyword[]): {
    total: number
    topKeyword: string
    trendingUp: number
} {
    const total = keywords.reduce((acc, k) => acc + k.count, 0)
    const sorted = [...keywords].sort((a, b) => b.count - a.count)
    const topKeyword = sorted[0]?.word ?? 'Unknown'
    const trendingUp = keywords.filter((k) => k.trend === 'up').length
    return { total, topKeyword, trendingUp }
}
