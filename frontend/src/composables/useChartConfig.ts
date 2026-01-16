/**
 * ECharts theme and configuration utilities for MintMine
 * Provides consistent styling across all charts
 */

import type { EChartsOption } from 'echarts'

// Brand color palette from tailwind.config.cjs
export const chartColors = {
    // Brand
    mint: '#A3E635',
    mintGlow: '#BEF264',
    mintDim: '#84CC16',

    // Sentiment colors
    positive: '#22c55e', // green-500
    neutral: '#6b7280',  // gray-500
    negative: '#ef4444', // red-500

    // UI colors
    background: '#0F172A',    // strata-900
    surface: '#1E293B',       // strata-800
    border: '#334155',        // strata-700
    textPrimary: '#F8FAFC',   // slate-50
    textSecondary: '#94A3B8', // slate-400
    textMuted: '#64748B',     // slate-500

    // Source brand colors
    reddit: '#FF4500',
    hackernews: '#FF6600',
    producthunt: '#DA552F',
    appstore: '#0D96F6',
    googleplay: '#34A853',

    // Accents
    blue: '#60A5FA',
    purple: '#C084FC',
    gold: '#FBBF24',
    pain: '#F43F5E',
}

// Gradient definitions for premium look
export const gradients = {
    mint: {
        type: 'linear' as const,
        x: 0,
        y: 0,
        x2: 0,
        y2: 1,
        colorStops: [
            { offset: 0, color: 'rgba(163, 230, 53, 0.8)' },
            { offset: 1, color: 'rgba(163, 230, 53, 0.1)' },
        ],
    },
    positive: {
        type: 'linear' as const,
        x: 0,
        y: 0,
        x2: 0,
        y2: 1,
        colorStops: [
            { offset: 0, color: 'rgba(34, 197, 94, 0.7)' },
            { offset: 1, color: 'rgba(34, 197, 94, 0.05)' },
        ],
    },
    neutral: {
        type: 'linear' as const,
        x: 0,
        y: 0,
        x2: 0,
        y2: 1,
        colorStops: [
            { offset: 0, color: 'rgba(107, 114, 128, 0.7)' },
            { offset: 1, color: 'rgba(107, 114, 128, 0.05)' },
        ],
    },
    negative: {
        type: 'linear' as const,
        x: 0,
        y: 0,
        x2: 0,
        y2: 1,
        colorStops: [
            { offset: 0, color: 'rgba(239, 68, 68, 0.7)' },
            { offset: 1, color: 'rgba(239, 68, 68, 0.05)' },
        ],
    },
    purple: {
        type: 'linear' as const,
        x: 0,
        y: 0,
        x2: 0,
        y2: 1,
        colorStops: [
            { offset: 0, color: 'rgba(192, 132, 252, 0.8)' },
            { offset: 1, color: 'rgba(192, 132, 252, 0.1)' },
        ],
    },
    blue: {
        type: 'linear' as const,
        x: 0,
        y: 0,
        x2: 0,
        y2: 1,
        colorStops: [
            { offset: 0, color: 'rgba(96, 165, 250, 0.8)' },
            { offset: 1, color: 'rgba(96, 165, 250, 0.1)' },
        ],
    },
}

/**
 * Base chart options with MintMine styling
 */
export function getBaseChartOptions(): Partial<EChartsOption> {
    return {
        backgroundColor: 'transparent',
        textStyle: {
            fontFamily: 'Lexend, sans-serif',
            color: chartColors.textSecondary,
        },
        grid: {
            left: 12,
            right: 12,
            top: 24,
            bottom: 24,
            containLabel: true,
        },
        tooltip: {
            trigger: 'axis',
            backgroundColor: chartColors.surface,
            borderColor: chartColors.border,
            borderWidth: 1,
            textStyle: {
                color: chartColors.textPrimary,
                fontSize: 12,
            },
            axisPointer: {
                type: 'cross',
                crossStyle: {
                    color: chartColors.textMuted,
                },
                lineStyle: {
                    color: chartColors.border,
                    type: 'dashed',
                },
            },
        },
    }
}

/**
 * Axis styling options
 */
export function getAxisOptions() {
    return {
        xAxis: {
            axisLine: {
                show: false,
            },
            axisTick: {
                show: false,
            },
            axisLabel: {
                color: chartColors.textMuted,
                fontSize: 10,
            },
            splitLine: {
                show: false,
            },
        },
        yAxis: {
            axisLine: {
                show: false,
            },
            axisTick: {
                show: false,
            },
            axisLabel: {
                color: chartColors.textMuted,
                fontSize: 10,
            },
            splitLine: {
                lineStyle: {
                    color: chartColors.border,
                    opacity: 0.3,
                },
            },
        },
    }
}

/**
 * Legend styling options
 */
export function getLegendOptions() {
    return {
        legend: {
            textStyle: {
                color: chartColors.textSecondary,
                fontSize: 11,
            },
            icon: 'circle',
            itemWidth: 8,
            itemHeight: 8,
            itemGap: 16,
        },
    }
}

/**
 * Brush selection options for interactive filtering
 */
export function getBrushOptions() {
    return {
        brush: {
            toolbox: ['lineX', 'clear'],
            brushLink: 'all',
            xAxisIndex: 0,
            brushStyle: {
                borderWidth: 1,
                color: 'rgba(163, 230, 53, 0.2)',
                borderColor: chartColors.mint,
            },
            outOfBrush: {
                colorAlpha: 0.3,
            },
        },
        toolbox: {
            show: false,
        },
    }
}

/**
 * Format date for chart display
 */
export function formatChartDate(dateStr: string): string {
    const date = new Date(dateStr)
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

/**
 * Format numbers with K/M suffix
 */
export function formatNumber(num: number): string {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M'
    }
    if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K'
    }
    return num.toString()
}
