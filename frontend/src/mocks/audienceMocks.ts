/**
 * Audience Tab Mock Data Generators
 * 
 * Generates realistic audience analytics data including:
 * - Persona distribution (inferred from post content, subreddit, language)
 * - Experience levels (beginner, intermediate, expert)
 * - Sentiment breakdown by persona
 */

// Persona types based on user behavior patterns
export interface Persona {
    id: string
    name: string
    count: number
    percentage: number
    description: string
}

export interface ExperienceLevel {
    id: string
    level: string
    count: number
    percentage: number
}

export interface PersonaSentiment {
    personaId: string
    personaName: string
    positive: number
    neutral: number
    negative: number
    total: number
}

/**
 * Generate persona distribution data
 * Personas are inferred from:
 * - Subreddit participation (r/startups → Founders, r/webdev → Developers)
 * - Self-identification phrases ("As a PM...", "I'm a founder...")
 * - Language patterns and terminology
 */
export function generatePersonaDistribution(): Persona[] {
    const personas: Persona[] = [
        {
            id: 'developer',
            name: 'Developers',
            count: Math.floor(Math.random() * 300) + 450,
            percentage: 0,
            description: 'Software engineers and technical users',
        },
        {
            id: 'founder',
            name: 'Founders & CEOs',
            count: Math.floor(Math.random() * 150) + 280,
            percentage: 0,
            description: 'Startup founders and executives',
        },
        {
            id: 'pm',
            name: 'Product Managers',
            count: Math.floor(Math.random() * 100) + 180,
            percentage: 0,
            description: 'PMs and product leads',
        },
        {
            id: 'designer',
            name: 'Designers',
            count: Math.floor(Math.random() * 80) + 120,
            percentage: 0,
            description: 'UX/UI and product designers',
        },
        {
            id: 'marketer',
            name: 'Marketers',
            count: Math.floor(Math.random() * 60) + 90,
            percentage: 0,
            description: 'Growth and marketing professionals',
        },
        {
            id: 'freelancer',
            name: 'Freelancers',
            count: Math.floor(Math.random() * 40) + 60,
            percentage: 0,
            description: 'Independent consultants and contractors',
        },
        {
            id: 'other',
            name: 'Other',
            count: Math.floor(Math.random() * 30) + 40,
            percentage: 0,
            description: 'Unclassified or general users',
        },
    ]

    // Calculate percentages
    const total = personas.reduce((acc, p) => acc + p.count, 0)
    personas.forEach((p) => {
        p.percentage = Math.round((p.count / total) * 100)
    })

    return personas
}

/**
 * Generate experience level distribution
 * Inferred from:
 * - Terminology complexity
 * - Question types (beginner questions vs. advanced discussions)
 * - Account age and engagement history
 */
export function generateExperienceLevels(): ExperienceLevel[] {
    const beginner = Math.floor(Math.random() * 100) + 200
    const intermediate = Math.floor(Math.random() * 150) + 350
    const expert = Math.floor(Math.random() * 100) + 150

    const total = beginner + intermediate + expert

    return [
        {
            id: 'beginner',
            level: 'Beginner',
            count: beginner,
            percentage: Math.round((beginner / total) * 100),
        },
        {
            id: 'intermediate',
            level: 'Intermediate',
            count: intermediate,
            percentage: Math.round((intermediate / total) * 100),
        },
        {
            id: 'expert',
            level: 'Expert',
            count: expert,
            percentage: Math.round((expert / total) * 100),
        },
    ]
}

/**
 * Generate sentiment breakdown by persona
 * Shows how each persona type feels about the topic
 */
export function generatePersonaSentiment(): PersonaSentiment[] {
    const personas = [
        { id: 'developer', name: 'Developers' },
        { id: 'founder', name: 'Founders' },
        { id: 'pm', name: 'PMs' },
        { id: 'designer', name: 'Designers' },
        { id: 'marketer', name: 'Marketers' },
    ]

    return personas.map((p) => {
        // Create varied sentiment distributions per persona
        let positive: number, neutral: number, negative: number

        switch (p.id) {
            case 'developer':
                // Developers tend to be more critical
                positive = Math.floor(Math.random() * 30) + 25
                neutral = Math.floor(Math.random() * 20) + 30
                negative = Math.floor(Math.random() * 25) + 35
                break
            case 'founder':
                // Founders are solution-focused, slightly more positive
                positive = Math.floor(Math.random() * 25) + 35
                neutral = Math.floor(Math.random() * 20) + 25
                negative = Math.floor(Math.random() * 20) + 25
                break
            case 'pm':
                // PMs are balanced
                positive = Math.floor(Math.random() * 20) + 30
                neutral = Math.floor(Math.random() * 25) + 35
                negative = Math.floor(Math.random() * 20) + 25
                break
            case 'designer':
                // Designers focus on UX pain points
                positive = Math.floor(Math.random() * 20) + 25
                neutral = Math.floor(Math.random() * 20) + 30
                negative = Math.floor(Math.random() * 25) + 35
                break
            default:
                // Marketers - varied
                positive = Math.floor(Math.random() * 25) + 30
                neutral = Math.floor(Math.random() * 20) + 30
                negative = Math.floor(Math.random() * 20) + 30
        }

        const total = positive + neutral + negative

        return {
            personaId: p.id,
            personaName: p.name,
            positive: Math.round((positive / total) * 100),
            neutral: Math.round((neutral / total) * 100),
            negative: Math.round((negative / total) * 100),
            total,
        }
    })
}

/**
 * Calculate audience totals from persona data
 */
export function calculateAudienceTotals(personas: Persona[]): {
    total: number
    topPersona: string
} {
    const total = personas.reduce((acc, p) => acc + p.count, 0)
    const sorted = [...personas].sort((a, b) => b.count - a.count)
    const topPersona = sorted[0]?.name ?? 'Unknown'
    return { total, topPersona }
}
