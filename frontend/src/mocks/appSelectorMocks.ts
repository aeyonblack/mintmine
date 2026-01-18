/**
 * Mock data for App Selector (Search -> Select -> Scrape workflow)
 * TODO: Remove when backend integration is complete
 */

export interface AppCandidate {
    id: string
    title: string
    developer: string
    icon: string
    source: 'googleplay' | 'appstore'
    score: number
    ratingsCount: number
}

/**
 * Mock app search results for different queries
 */
export function generateMockAppCandidates(
    query: string,
    sources: string[]
): AppCandidate[] {
    const results: AppCandidate[] = []
    const normalizedQuery = query.toLowerCase()

    // Google Play mock apps
    if (sources.includes('googleplay')) {
        if (normalizedQuery.includes('obsidian')) {
            results.push(
                {
                    id: 'md.obsidian',
                    title: 'Obsidian',
                    developer: 'Dynalist Inc.',
                    icon: 'https://play-lh.googleusercontent.com/8hV19bIBPWFOsWn0E16f26sLlYVoVxdyqe28VCKqZxYNR4cqNfXzCdF9NaEVVXuU6t0=w240-h480',
                    source: 'googleplay',
                    score: 4.2,
                    ratingsCount: 12500,
                },
                {
                    id: 'com.taskforge.obsidiantasks',
                    title: 'TaskForge - Obsidian Tasks',
                    developer: 'TaskForge Labs',
                    icon: 'https://play-lh.googleusercontent.com/placeholder1',
                    source: 'googleplay',
                    score: 4.8,
                    ratingsCount: 3200,
                },
                {
                    id: 'com.obsidianmd.companion',
                    title: 'Obsidian Companion',
                    developer: 'Third Party Dev',
                    icon: 'https://play-lh.googleusercontent.com/placeholder2',
                    source: 'googleplay',
                    score: 3.9,
                    ratingsCount: 890,
                }
            )
        } else if (normalizedQuery.includes('invoice')) {
            results.push(
                {
                    id: 'com.freshbooks.android',
                    title: 'FreshBooks Invoicing',
                    developer: 'FreshBooks',
                    icon: 'https://play-lh.googleusercontent.com/placeholder-freshbooks',
                    source: 'googleplay',
                    score: 4.5,
                    ratingsCount: 45000,
                },
                {
                    id: 'com.invoicesimple',
                    title: 'Invoice Simple',
                    developer: 'Invoice Simple Inc',
                    icon: 'https://play-lh.googleusercontent.com/placeholder-invoicesimple',
                    source: 'googleplay',
                    score: 4.7,
                    ratingsCount: 28000,
                },
                {
                    id: 'com.zoho.invoice',
                    title: 'Zoho Invoice',
                    developer: 'Zoho Corporation',
                    icon: 'https://play-lh.googleusercontent.com/placeholder-zoho',
                    source: 'googleplay',
                    score: 4.3,
                    ratingsCount: 15000,
                }
            )
        } else {
            // Generic fallback
            results.push({
                id: 'com.example.app',
                title: `${query} App`,
                developer: 'Example Developer',
                icon: 'https://via.placeholder.com/96',
                source: 'googleplay',
                score: 4.0,
                ratingsCount: 1000,
            })
        }
    }

    // App Store mock apps
    if (sources.includes('appstore')) {
        if (normalizedQuery.includes('obsidian')) {
            results.push(
                {
                    id: '1557175442',
                    title: 'Obsidian - Connected Notes',
                    developer: 'Dynalist Inc.',
                    icon: 'https://is1-ssl.mzstatic.com/image/thumb/Purple116/placeholder',
                    source: 'appstore',
                    score: 4.3,
                    ratingsCount: 8900,
                },
                {
                    id: '1556789234',
                    title: 'Obsidian Tasks Manager',
                    developer: 'Independent Dev',
                    icon: 'https://is1-ssl.mzstatic.com/image/thumb/Purple116/placeholder2',
                    source: 'appstore',
                    score: 4.1,
                    ratingsCount: 1200,
                }
            )
        } else if (normalizedQuery.includes('invoice')) {
            results.push(
                {
                    id: '954516170',
                    title: 'FreshBooks Accounting',
                    developer: 'FreshBooks',
                    icon: 'https://is1-ssl.mzstatic.com/placeholder-freshbooks-ios',
                    source: 'appstore',
                    score: 4.6,
                    ratingsCount: 32000,
                },
                {
                    id: '1098827990',
                    title: 'Invoice & Estimate by Wave',
                    developer: 'Wave Financial Inc.',
                    icon: 'https://is1-ssl.mzstatic.com/placeholder-wave',
                    source: 'appstore',
                    score: 4.4,
                    ratingsCount: 18000,
                }
            )
        } else {
            results.push({
                id: '999999999',
                title: `${query} for iOS`,
                developer: 'Example Developer',
                icon: 'https://via.placeholder.com/96',
                source: 'appstore',
                score: 4.2,
                ratingsCount: 500,
            })
        }
    }

    return results
}
