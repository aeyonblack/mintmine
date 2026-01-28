<script setup lang="ts">
/**
 * KeywordTimelineChart - Interactive timeline showing keyword trends over time
 *
 * FEATURES:
 * - Shows top 10 keywords with timeline data
 * - Configurable time period (week, 2 weeks, month, 3 months)
 * - Smooth line charts with gradient fills
 * - Interactive: hover to see values, click to toggle keywords
 * - Category-colored lines matching bubble chart
 * - Zoom and pan support
 */
import { ref, computed, inject, type Ref } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
} from '@/composables/useChartConfig'
import type { Keyword } from '@/mocks/keywordsMocks'
import type { NormalizedResult } from '@/types/search'
import type { EChartsOption } from 'echarts'
import { HelpCircle } from 'lucide-vue-next'

const props = defineProps<{
  data: Keyword[]
  selectedKeywords: string[]
}>()

const emit = defineEmits<{
  (e: 'keywordToggled', keywordId: string, keywordWord: string): void
}>()

// Inject search results to calculate date range
const searchResults = inject<Ref<NormalizedResult[]>>('searchResults', ref([]))

// Help panel state
const showHelp = ref(false)

// Time period options
type TimePeriod = 'week' | '2weeks' | 'month' | '3months'
const selectedPeriod = ref<TimePeriod>('month')

// Category colors (matching bubble chart)
const categoryColors: Record<string, string> = {
  feature: '#10b981', // Emerald
  pain: '#f43f5e', // Rose
  general: '#64748b', // Slate
  competitor: '#8b5cf6', // Violet
}

// Calculate date range of search results
const searchDateRange = computed(() => {
  if (!searchResults.value || searchResults.value.length === 0) {
    return null
  }

  const dates = searchResults.value.map(r => new Date(r.date).getTime())
  const minDate = new Date(Math.min(...dates))
  const maxDate = new Date(Math.max(...dates))
  const daysDiff = Math.ceil((maxDate.getTime() - minDate.getTime()) / (1000 * 60 * 60 * 24))

  return { minDate, maxDate, daysDiff }
})

// Available time periods based on search results range
const availablePeriods = computed(() => {
  const range = searchDateRange.value
  if (!range) return []

  const periods: { value: TimePeriod; label: string; days: number }[] = []

  if (range.daysDiff >= 7) {
    periods.push({ value: 'week', label: 'Past Week', days: 7 })
  }
  if (range.daysDiff >= 14) {
    periods.push({ value: '2weeks', label: 'Past 2 Weeks', days: 14 })
  }
  if (range.daysDiff >= 30) {
    periods.push({ value: 'month', label: 'Past Month', days: 30 })
  }
  if (range.daysDiff >= 90) {
    periods.push({ value: '3months', label: 'Past 3 Months', days: 90 })
  }

  return periods
})

// Auto-select appropriate default period
if (availablePeriods.value.length > 0) {
  // Default to month if available, otherwise longest available period
  const monthPeriod = availablePeriods.value.find(p => p.value === 'month')
  if (monthPeriod) {
    selectedPeriod.value = 'month'
  } else {
    selectedPeriod.value = availablePeriods.value[availablePeriods.value.length - 1]!.value
  }
}

// Get days to look back based on selected period
const daysToLookBack = computed(() => {
  const period = availablePeriods.value.find(p => p.value === selectedPeriod.value)
  return period?.days || 30
})

// Filter timeline data based on selected period
const filteredTimelineData = computed(() => {
  const lookbackDays = daysToLookBack.value
  const cutoffDate = new Date()
  cutoffDate.setDate(cutoffDate.getDate() - lookbackDays)

  return props.data
    .filter(k => k.timeline && k.timeline.length > 0)
    .map(keyword => ({
      ...keyword,
      timeline: keyword.timeline!.filter(t => {
        const pointDate = new Date(t.date)
        return pointDate >= cutoffDate
      })
    }))
    .filter(k => k.timeline.length > 0) // Only include if has data in range
    .slice(0, 10) // Top 10 keywords
})

// Check if keyword is selected
function isSelected(keywordId: string): boolean {
  return props.selectedKeywords.includes(keywordId)
}

// Chart options
const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()

  if (filteredTimelineData.value.length === 0) {
    const message = availablePeriods.value.length === 0
      ? 'Not enough search result history for timeline analysis'
      : 'No timeline data available for selected period'

    return {
      ...baseOptions,
      graphic: {
        type: 'text',
        left: 'center',
        top: 'center',
        style: {
          text: message,
          fill: chartColors.textMuted,
          fontSize: 14,
        },
      },
    }
  }

  const hasSelection = props.selectedKeywords.length > 0

  // Extract dates from first keyword (all have same buckets)
  const dates = filteredTimelineData.value[0]?.timeline.map(t => t.date) || []

  // Create series for each keyword
  const series = filteredTimelineData.value.map((keyword) => {
    const selected = isSelected(keyword.id)
    const color = categoryColors[keyword.category] || '#64748b'

    return {
      name: keyword.word,
      type: 'line',
      data: keyword.timeline.map(t => t.count),
      smooth: true,
      showSymbol: false,
      lineStyle: {
        width: selected ? 3 : hasSelection ? 1 : 2,
        color: color,
        opacity: !hasSelection || selected ? 1 : 0.25,
      },
      areaStyle: selected ? {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: color + '40' },
            { offset: 1, color: color + '00' }
          ]
        }
      } : undefined,
      emphasis: {
        lineStyle: {
          width: 3,
          opacity: 1,
        },
      },
    }
  })

  return {
    ...baseOptions,
    grid: {
      left: 50,
      right: 20,
      top: 50,
      bottom: 80,
      containLabel: false,
    },
    xAxis: {
      type: 'category',
      data: dates,
      boundaryGap: false,
      axisLine: {
        lineStyle: {
          color: 'rgba(148, 163, 184, 0.2)',
        },
      },
      axisTick: {
        show: false,
      },
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 10,
        formatter: (value: string) => {
          // Format date as MMM DD
          const date = new Date(value)
          return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
        },
        rotate: 45,
      },
      splitLine: {
        show: false,
      },
    },
    yAxis: {
      type: 'value',
      name: 'Documents',
      nameLocation: 'center',
      nameGap: 35,
      nameTextStyle: {
        color: chartColors.textMuted,
        fontSize: 11,
      },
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
          color: 'rgba(148, 163, 184, 0.1)',
          type: 'dashed',
        },
      },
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
        type: 'line',
        lineStyle: {
          color: 'rgba(245, 158, 11, 0.5)',
          type: 'dashed',
        },
      },
    },
    legend: {
      type: 'scroll',
      orient: 'horizontal',
      bottom: 0,
      left: 'center',
      itemWidth: 20,
      itemHeight: 2,
      textStyle: {
        color: chartColors.textSecondary,
        fontSize: 10,
      },
      pageTextStyle: {
        color: chartColors.textMuted,
      },
      formatter: (name: string) => {
        // Truncate long names
        return name.length > 20 ? name.slice(0, 20) + '…' : name
      },
    },
    dataZoom: [
      {
        type: 'inside',
        xAxisIndex: 0,
        filterMode: 'none',
        zoomOnMouseWheel: true,
        moveOnMouseMove: true,
      },
    ],
    series,
  }
})

function handleChartClick(params: any) {
  if (params.componentType === 'series') {
    // Find the keyword by name
    const keyword = keywordsWithTimeline.value.find(k => k.word === params.seriesName)
    if (keyword) {
      emit('keywordToggled', keyword.id, keyword.word)
    }
  }
}
</script>

<template>
  <div class="keyword-timeline-chart">
    <!-- Header -->
    <div class="flex items-center gap-2 mb-4">
      <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
        Keyword Trends Over Time
      </h3>
      <button
        @click="showHelp = true"
        class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
        aria-label="Learn more about this chart"
      >
        <HelpCircle :size="14" />
      </button>
    </div>

    <!-- Chart -->
    <BaseChart
      :option="chartOption"
      height="340px"
      @click="handleChartClick"
    />

    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Keyword Trends Over Time"
      description="This timeline shows how the top 10 keyword phrases have evolved over the past 8 weeks. Each line represents a different keyword, colored by category."
      :how-to-use="[
        'Hover over the chart to see exact counts for each week',
        'Click on a keyword line to filter results by that phrase',
        'Click on legend items to show/hide specific keywords',
        'Scroll wheel to zoom in on specific time periods',
        'Selected keywords show with thicker lines and gradient fill',
      ]"
      data-source="Timeline data is computed by bucketing documents into weekly periods and counting keyword occurrences in each period."
      @close="showHelp = false"
    />
  </div>
</template>
