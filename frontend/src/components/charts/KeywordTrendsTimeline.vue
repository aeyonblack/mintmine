<script setup lang="ts">
/**
 * KeywordTrendsTimeline - Multi-line time-series chart for keyword mentions.
 * Minimal, interactive, and consistent with Trends/Sources visual language.
 */
import { computed, ref } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
  getAxisOptions,
  formatChartDate,
} from '@/composables/useChartConfig'
import type { EChartsOption } from 'echarts'
import type { KeywordTrendPoint, KeywordTrendRange } from '@/types/analytics'
import { HelpCircle } from 'lucide-vue-next'

export interface KeywordTrendSeries {
  keyword: string
  points: KeywordTrendPoint[]
}

const props = defineProps<{
  series: KeywordTrendSeries[]
  trendRange: KeywordTrendRange
  rangeOptions: Array<{ id: KeywordTrendRange; label: string; days?: number }>
  visibleKeywords: string[]
  showAllKeywords: boolean
}>()

const emit = defineEmits<{
  (e: 'update:trendRange', value: KeywordTrendRange): void
  (e: 'update:visibleKeywords', value: string[]): void
  (e: 'update:showAllKeywords', value: boolean): void
}>()

const showHelp = ref(false)
const maxSelectable = 10

const activeKeywords = computed(() => props.visibleKeywords)

const collapsedKeywords = computed(() => {
  const selected = [...activeKeywords.value]
  const selectedSet = new Set(selected)
  const ordered = props.series.map((s) => s.keyword)
  const result: string[] = [...selected]

  for (const keyword of ordered) {
    if (result.length >= maxSelectable) break
    if (!selectedSet.has(keyword)) {
      result.push(keyword)
    }
  }

  return result.slice(0, maxSelectable)
})

const displayedSeries = computed(() => {
  if (props.showAllKeywords) return props.series
  const seriesMap = new Map(props.series.map((s) => [s.keyword, s]))
  return collapsedKeywords.value
    .map((keyword) => seriesMap.get(keyword))
    .filter(Boolean) as KeywordTrendSeries[]
})

const colorPalette = [
  chartColors.mint,
  '#60A5FA',
  '#F59E0B',
  '#8B5CF6',
  '#F43F5E',
  '#22C55E',
  '#38BDF8',
  '#EAB308',
  '#14B8A6',
  '#A855F7',
]

const keywordColors = computed(() => {
  const colorMap = new Map<string, string>()
  props.series.forEach((item, index) => {
    colorMap.set(item.keyword, colorPalette[index % colorPalette.length]!)
  })
  return colorMap
})

function toggleKeyword(keyword: string) {
  const current = props.visibleKeywords
  const idx = current.indexOf(keyword)
  if (idx > -1) {
    const next = current.filter((item) => item !== keyword)
    emit('update:visibleKeywords', next)
    return
  } else {
    if (current.length >= maxSelectable) {
      return
    }
    emit('update:visibleKeywords', [...current, keyword])
  }
}

const allDates = computed(() => {
  if (props.series.length === 0) return []
  return props.series[0]?.points.map((p) => p.date) ?? []
})

const filteredDates = computed(() => {
  const dates = allDates.value
  if (dates.length === 0) return []
  const option = props.rangeOptions.find((opt) => opt.id === props.trendRange)
  if (!option?.days) return dates

  const latest = new Date(dates[dates.length - 1]!)
  const start = new Date(latest)
  start.setDate(latest.getDate() - (option.days - 1))

  return dates.filter((d) => new Date(d) >= start)
})

const seriesData = computed(() => {
  const dates = filteredDates.value
  if (dates.length === 0) return []
  return props.series.map((series) => {
    const pointsMap = new Map(series.points.map((p) => [p.date, p.count]))
    const isActive = activeKeywords.value.includes(series.keyword)
    return {
      keyword: series.keyword,
      data: isActive ? dates.map((date) => pointsMap.get(date) ?? 0) : [],
      isActive,
    }
  })
})

const hasHourlyBuckets = computed(() => {
  return filteredDates.value.some((value) => {
    const date = new Date(value)
    return date.getHours() !== 0 || date.getMinutes() !== 0
  })
})

function formatTrendLabel(value: string): string {
  const date = new Date(value)
  if (hasHourlyBuckets.value) {
    return date.toLocaleString('en-US', { month: 'short', day: 'numeric', hour: 'numeric' })
  }
  return formatChartDate(value)
}

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  const axisOptions = getAxisOptions()
  const dates = filteredDates.value

  const hasActiveLines = activeKeywords.value.length > 0
  const showMessage = dates.length === 0 || !hasActiveLines
  const message =
    props.series.length === 0
      ? 'No keyword trend data available'
      : 'Select keywords to display trend lines'

  return {
    ...baseOptions,
    graphic: showMessage
      ? {
          type: 'text',
          left: 'center',
          top: 'center',
          style: {
            text: message,
            fill: chartColors.textMuted,
            fontSize: 12,
          },
        }
      : [],
    grid: {
      left: 18,
      right: 18,
      top: 24,
      bottom: 32,
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      data: dates,
      ...axisOptions.xAxis,
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 10,
        formatter: (value: string) => formatTrendLabel(value),
        interval: Math.floor(dates.length / 6),
      },
      boundaryGap: false,
    },
    yAxis: {
      type: 'value',
      ...axisOptions.yAxis,
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 10,
      },
      splitLine: {
        lineStyle: {
          color: chartColors.border,
          opacity: 0.25,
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
      formatter: (params: unknown) => {
        const items = params as Array<{
          axisValue: string
          seriesName: string
          value: number
          color: string
        }>
        if (!Array.isArray(items) || !items[0]) return ''
        const date = formatTrendLabel(items[0].axisValue)
        let html = `<div style="font-weight: 500; margin-bottom: 8px;">${date}</div>`
        items.forEach((item) => {
          html += `
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
              <span style="background: ${item.color}; width: 8px; height: 8px; border-radius: 50%;"></span>
              <span style="color: ${chartColors.textSecondary};">${item.seriesName}</span>
              <span style="font-weight: 600; margin-left: auto;">${item.value}</span>
            </div>
          `
        })
        return html
      },
    },
    series: seriesData.value.map((series) => ({
      name: series.keyword,
      type: 'line',
      data: series.data,
      smooth: 0.35,
      symbol: 'none',
      lineStyle: {
        width: 2,
        color: keywordColors.value.get(series.keyword),
        opacity: series.isActive ? 1 : 0,
      },
      itemStyle: {
        color: keywordColors.value.get(series.keyword),
        opacity: series.isActive ? 1 : 0,
      },
      emphasis: {
        focus: 'series',
        lineStyle: {
          width: 3,
        },
      },
    })),
  }
})
</script>

<template>
  <div class="keyword-trends">
    <div class="flex items-center justify-between mb-3">
      <div>
        <div class="flex items-center gap-2">
          <h3 class="text-sm font-bold uppercase text-primary">Keyword Trends</h3>
          <button
            @click="showHelp = true"
            class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
            aria-label="Learn more about this chart"
          >
            <HelpCircle :size="14" />
          </button>
        </div>
        <p class="text-xs text-tertiary mt-1">Track keyword mentions over time</p>
      </div>

      <div
        class="inline-flex items-center gap-1 px-1 py-0.5 rounded-full border border-strata-700/50 bg-strata-900/30"
      >
        <button
          v-for="option in rangeOptions"
          :key="option.id"
          @click="emit('update:trendRange', option.id)"
          :class="[
            'px-3 py-0.5 text-[13px] rounded-full transition-colors',
            trendRange === option.id
              ? 'bg-info-900/20 text-info-100'
              : 'text-secondary hover:text-primary hover:scale-105',
          ]"
        >
          {{ option.label }}
        </button>
      </div>
    </div>

    <BaseChart :option="chartOption" height="260px" />

    <div class="flex items-center justify-between mt-4 border-b pb-2 border-strata-700/50">
      <div class="text-[14px] text-tertiary">
        Showing {{ activeKeywords.length }} of {{ props.series.length }} keywords
      </div>
      <button
        v-if="props.series.length > maxSelectable"
        @click="emit('update:showAllKeywords', !props.showAllKeywords)"
        class="text-[14px] text-secondary transition-colors hover:text-primary"
      >
        {{ props.showAllKeywords ? 'Collapse list' : 'Show all keywords' }}
      </button>
    </div>

    <div class="flex flex-wrap gap-2 mt-3">
      <button
        v-for="series in displayedSeries"
        :key="series.keyword"
        @click="toggleKeyword(series.keyword)"
        :disabled="
          !activeKeywords.includes(series.keyword) && activeKeywords.length >= maxSelectable
        "
        class="flex items-center gap-2 px-2.5 py-1 rounded-full border text-[11px] transition-all"
        :class="[
          activeKeywords.includes(series.keyword)
            ? 'border-strata-700 text-primary bg-strata-800/40'
            : 'border-strata-800 text-tertiary opacity-60',
          !activeKeywords.includes(series.keyword) && activeKeywords.length >= maxSelectable
            ? 'cursor-not-allowed opacity-40'
            : 'hover:border-strata-600',
        ]"
      >
        <span
          class="w-2 h-2 rounded-full"
          :style="{ backgroundColor: keywordColors.get(series.keyword) }"
        />
        {{ series.keyword }}
      </button>
    </div>

    <ChartHelpPanel
      :open="showHelp"
      title="Keyword Trends"
      description="Track how frequently selected keywords appear over time."
      :how-to-use="[
        'Use the range selector to zoom into recent activity',
        'Click keyword pills to toggle lines (up to 10 at a time)',
        'Hover on the chart for exact counts by day',
      ]"
      data-source="Keywords are extracted from search results and aggregated into time buckets."
      @close="showHelp = false"
    />
  </div>
</template>
