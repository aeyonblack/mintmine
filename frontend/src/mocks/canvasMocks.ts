/**
 * Mock data generators for Canvas charts
 * Generates realistic time-series and analytics data for visualization
 */

import type { Sentiment } from '@/stores/canvasFilters'

export interface TrendDataPoint {
    date: string
    count: number
    signalStrength: number // 0-100 normalized pain signal
    positive: number
    neutral: number
    negative: number
}

export interface SentimentSummary {
    positive: number
    neutral: number
    negative: number
    total: number
}

/**
 * Generate realistic trend timeline data for the past 30 days
 * Includes volume count and normalized signal strength
 */
export function generateTrendTimelineData(): TrendDataPoint[] {
    const data: TrendDataPoint[] = []
    const now = new Date()

    // Generate 30 days of data
    for (let i = 29; i >= 0; i--) {
        const date = new Date(now)
        date.setDate(date.getDate() - i)

        // Base count with some randomness and weekly patterns
        const dayOfWeek = date.getDay()
        const weekendFactor = dayOfWeek === 0 || dayOfWeek === 6 ? 0.6 : 1
        const baseCount = Math.floor((Math.random() * 40 + 20) * weekendFactor)

        // Add spikes on certain days for realism
        const spikeDay = i === 5 || i === 12 || i === 20
        const count = spikeDay ? baseCount * 2.5 : baseCount

        // Signal strength - higher on spike days, varies otherwise
        // This represents the normalized importance/pain signal
        const baseSignal = 40 + Math.random() * 30
        const signalStrength = spikeDay
            ? Math.min(95, baseSignal + 30 + Math.random() * 15)
            : baseSignal

        // Distribute sentiment
        const negativeRatio = 0.25 + Math.random() * 0.15
        const positiveRatio = 0.35 + Math.random() * 0.15
        const neutralRatio = 1 - negativeRatio - positiveRatio

        data.push({
            date: date.toISOString().split('T')[0] ?? '',
            count: Math.round(count),
            signalStrength: Math.round(signalStrength),
            positive: Math.round(count * positiveRatio),
            neutral: Math.round(count * neutralRatio),
            negative: Math.round(count * negativeRatio),
        })
    }

    return data
}

/**
 * Calculate sentiment summary from trend data
 */
export function calculateSentimentSummary(data: TrendDataPoint[]): SentimentSummary {
    const summary = data.reduce(
        (acc, point) => ({
            positive: acc.positive + point.positive,
            neutral: acc.neutral + point.neutral,
            negative: acc.negative + point.negative,
            total: acc.total + point.count,
        }),
        { positive: 0, neutral: 0, negative: 0, total: 0 }
    )

    return summary
}

/**
 * Calculate average signal strength from trend data
 */
export function calculateAverageSignal(data: TrendDataPoint[]): number {
    if (data.length === 0) return 0
    const total = data.reduce((acc, point) => acc + point.signalStrength, 0)
    return Math.round(total / data.length)
}

/**
 * Filter trend data by sentiment types
 */
export function filterTrendDataBySentiment(
    data: TrendDataPoint[],
    sentiments: Sentiment[]
): TrendDataPoint[] {
    if (sentiments.length === 0) return data

    return data.map((point) => {
        const filtered: TrendDataPoint = {
            ...point,
            count: 0,
            positive: sentiments.includes('positive') ? point.positive : 0,
            neutral: sentiments.includes('neutral') ? point.neutral : 0,
            negative: sentiments.includes('negative') ? point.negative : 0,
        }
        filtered.count = filtered.positive + filtered.neutral + filtered.negative
        return filtered
    })
}

/**
 * Filter trend data by date range
 */
export function filterTrendDataByDateRange(
    data: TrendDataPoint[],
    startDate: Date,
    endDate: Date
): TrendDataPoint[] {
    return data.filter((point) => {
        const date = new Date(point.date)
        return date >= startDate && date <= endDate
    })
}
