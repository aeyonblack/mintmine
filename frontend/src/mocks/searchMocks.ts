/**
 * Mock data generators for SearchView
 * Used for offline development and testing when USE_MOCK_DATA is true
 */
import type {
    UnifiedSearchRequest,
    UnifiedSearchResponse,
    NormalizedResult,
    SourceMetadata,
} from '@/types/search'

export interface SearchResult {
    id: string
    source: string
    title: string
    content: string
    metadata: Record<string, unknown>
}

/**
 * Generate mock search results based on selected sources
 * @param selectedSources Array of source IDs to generate results for
 * @returns Array of mock search results
 */
export function generateMockResults(selectedSources: string[]): SearchResult[] {
    const mockData: SearchResult[] = []

    if (selectedSources.includes('reddit')) {
        mockData.push(
            {
                id: 'reddit-1',
                source: 'reddit',
                title: 'Best project management tools for remote teams',
                content:
                    'I have been using Asana for project management but finding it too complex for our small team of 5. Looking for something simple yet powerful enough to handle multiple projects. Any recommendations?',
                metadata: {
                    subreddit: 'projectmanagement',
                    author: 'remote_worker_123',
                    upvotes: 247,
                    comments: 83,
                    date: '2024-01-10',
                },
            },
            {
                id: 'reddit-2',
                source: 'reddit',
                title: 'Why do all PM tools feel bloated these days?',
                content:
                    'Seems like every project management tool tries to do everything. I just need task lists, deadlines, and collaboration. Why is this so hard to find?',
                metadata: {
                    subreddit: 'SaaS',
                    author: 'minimalist_pm',
                    upvotes: 892,
                    comments: 234,
                    date: '2024-01-09',
                },
            },
            {
                id: 'reddit-3',
                source: 'reddit',
                title: 'Finally found a tool that works for our startup',
                content:
                    'After trying 10+ project management apps, we found one that fits perfectly. Clean UI, fast performance, and great mobile apps. Game changer for our distributed team.',
                metadata: {
                    subreddit: 'startups',
                    author: 'founder_life',
                    upvotes: 1534,
                    comments: 412,
                    date: '2024-01-08',
                },
            },
            {
                id: 'reddit-4',
                source: 'reddit',
                title: 'The project management tool paradox',
                content:
                    'We spend more time managing our project management tool than actually managing projects. Does anyone else feel this way? Looking for dead simple alternatives.',
                metadata: {
                    subreddit: 'productivity',
                    author: 'efficiency_guru',
                    upvotes: 3241,
                    comments: 678,
                    date: '2024-01-07',
                },
            },
        )
    }

    if (selectedSources.includes('hackernews')) {
        mockData.push(
            {
                id: 'hn-1',
                source: 'hackernews',
                title: 'Show HN: Built a minimal project tracking tool',
                content:
                    'After struggling with bloated PM tools, I built a minimal alternative focused on simplicity. Would love feedback from the community.',
                metadata: {
                    author: 'builder_dev',
                    points: 342,
                    comments: 127,
                    date: '2024-01-09',
                },
            },
            {
                id: 'hn-2',
                source: 'hackernews',
                title: 'The state of project management in 2024',
                content:
                    'Interesting article analyzing why most PM tools fail to meet user needs. Too much complexity, not enough focus on core workflows.',
                metadata: {
                    author: 'tech_analyst',
                    points: 1247,
                    comments: 342,
                    date: '2024-01-08',
                },
            },
            {
                id: 'hn-3',
                source: 'hackernews',
                title: 'Ask HN: What project management tool does your team use?',
                content:
                    'Curious what the HN community uses for project management. Bonus points if it is self-hosted and privacy-focused.',
                metadata: {
                    author: 'privacy_dev',
                    points: 567,
                    comments: 289,
                    date: '2024-01-06',
                },
            },
        )
    }

    if (selectedSources.includes('producthunt')) {
        mockData.push(
            {
                id: 'ph-1',
                source: 'producthunt',
                title: 'TaskFlow - Minimal Project Management',
                content:
                    'A beautiful, simple project management tool for small teams. No bloat, just what you need.',
                metadata: {
                    upvotes: 892,
                    comments: 45,
                    date: '2024-01-08',
                    tagline: 'Project management without the complexity',
                },
            },
            {
                id: 'ph-2',
                source: 'producthunt',
                title: 'ProjectLite - Lightweight Team Collaboration',
                content:
                    'Stop fighting with complex tools. ProjectLite gives you exactly what you need to manage projects and nothing more.',
                metadata: {
                    upvotes: 1456,
                    comments: 87,
                    date: '2024-01-07',
                    tagline: 'Simple collaboration for modern teams',
                },
            },
        )
    }

    if (selectedSources.includes('googleplay')) {
        mockData.push(
            {
                id: 'gp-1',
                source: 'googleplay',
                title: 'Great app but needs better project views',
                content:
                    'The app is really good for task management but the project overview is lacking. Would love to see a kanban view or timeline view for better project visualization.',
                metadata: {
                    rating: 4,
                    author: 'Alex M.',
                    date: '2024-01-07',
                    appName: 'TaskMaster Pro',
                    verified: true,
                },
            },
            {
                id: 'gp-2',
                source: 'googleplay',
                title: 'Finally a PM tool that makes sense!',
                content:
                    'Been using this for 3 months now and my team loves it. The mobile app is super responsive and syncs perfectly with desktop. Highly recommend for remote teams.',
                metadata: {
                    rating: 5,
                    author: 'Jennifer R.',
                    date: '2024-01-06',
                    appName: 'TeamFlow',
                    verified: true,
                },
            },
            {
                id: 'gp-3',
                source: 'googleplay',
                title: 'Good but notifications are broken',
                content:
                    'The app itself is decent for managing projects but I keep missing deadlines because notifications are unreliable. Fix this and it would be 5 stars.',
                metadata: {
                    rating: 3,
                    author: 'David L.',
                    date: '2024-01-05',
                    appName: 'ProjectHub',
                    verified: false,
                },
            },
        )
    }

    if (selectedSources.includes('appstore')) {
        mockData.push(
            {
                id: 'as-1',
                source: 'appstore',
                title: 'Perfect for small teams',
                content:
                    'We switched from Jira to this app and productivity has increased. The simple interface makes it easy for everyone to use without training.',
                metadata: {
                    rating: 5,
                    author: 'Sarah K.',
                    date: '2024-01-06',
                    appName: 'TeamSync',
                    verified: true,
                },
            },
            {
                id: 'as-2',
                source: 'appstore',
                title: 'Best project app on iOS',
                content:
                    'Love how clean and intuitive this is. The widgets are super helpful and I can see my tasks right from the home screen. Worth every penny!',
                metadata: {
                    rating: 5,
                    author: 'Michael B.',
                    date: '2024-01-05',
                    appName: 'FlowTask',
                    verified: true,
                },
            },
            {
                id: 'as-3',
                source: 'appstore',
                title: 'Great potential but needs polish',
                content:
                    'The core features are solid but the app crashes occasionally when syncing large projects. Customer support is responsive though. Excited to see where this goes.',
                metadata: {
                    rating: 4,
                    author: 'Emma T.',
                    date: '2024-01-04',
                    appName: 'QuickProject',
                    verified: true,
                },
            },
        )
    }

    return mockData
}

/**
 * Generate a mock UnifiedSearchResponse matching the API contract
 */
export function generateMockResponse(request: UnifiedSearchRequest): UnifiedSearchResponse {
    const mockResults = generateMockResults(request.sources)

    // Convert SearchResult to NormalizedResult format
    const normalizedResults: NormalizedResult[] = mockResults.map((r) => ({
        id: r.id,
        source: r.source,
        source_id: r.id.split('-')[1] || r.id,
        result_type: r.source === 'googleplay' || r.source === 'appstore' ? 'review' : 'post',
        title: r.title,
        content: r.content,
        url: `https://example.com/${r.source}/${r.id}`,
        author: (r.metadata.author as string) || 'unknown',
        date: new Date().toISOString(),
        engagement: {
            upvotes: (r.metadata.upvotes as number) || (r.metadata.points as number) || 0,
            comments: (r.metadata.comments as number) || 0,
        },
        metadata: r.metadata,
    }))

    // Generate source breakdown
    const sourceBreakdown: SourceMetadata[] = request.sources.map((source) => {
        const count = normalizedResults.filter((r) => r.source === source).length
        return {
            source,
            success: true,
            fetched_count: count,
            final_count: count,
            timing_ms: Math.floor(200 + Math.random() * 500),
        }
    })

    return {
        success: true,
        query: request.query,
        total_results: normalizedResults.length,
        results: normalizedResults,
        sources_queried: request.sources,
        source_breakdown: sourceBreakdown,
        timing_ms: Math.floor(500 + Math.random() * 1000),
        message: 'Mock search results',
    }
}
