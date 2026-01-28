<script setup lang="ts">
/**
 * KeywordTrendsTimeline - Multi-line time-series chart for top keyword mentions.
 * Minimal, interactive, and consistent with Trends/Sources visual language.
 */
import { computed, ref, watch } from 'vue'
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
}>()

const emit = defineEmits<{
  (e: 'update:trendRange', value: KeywordTrendRange): void
}>()

const showHelp = ref(false)
const visibleKeywords = ref<string[]>([])

const activeKeywords = computed(() => visibleKeywords.value)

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
  const idx = visibleKeywords.value.indexOf(keyword)
  if (idx > -1) {
    visibleKeywords.value.splice(idx, 1)
  } else {
    visibleKeywords.value.push(keyword)
  }
  if (visibleKeywords.value.length === 0) {
    visibleKeywords.value = props.series.map((s) => s.keyword)
  }
}

watch(
  () => props.series,
  (series) => {
    const keys = series.map((s) => s.keyword)
    if (visibleKeywords.value.length === 0) {
      visibleKeywords.value = keys
      return
    }
    visibleKeywords.value = visibleKeywords.value.filter((key) => keys.includes(key))
    if (visibleKeywords.value.length === 0) {
      visibleKeywords.value = keys
    }
  },
  { immediate: true },
)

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

const filteredSeries = computed(() => {
  const dates = filteredDates.value
  if (dates.length === 0) return []
  return props.series
    .filter((s) => activeKeywords.value.includes(s.keyword))
    .map((series) => {
      const pointsMap = new Map(series.points.map((p) => [p.date, p.count]))
      return {
        keyword: series.keyword,
        data: dates.map((date) => pointsMap.get(date) ?? 0),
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

  if (dates.length === 0 || filteredSeries.value.length === 0) {
    return {
      ...baseOptions,
      graphic: {
        type: 'text',
        left: 'center',
        top: 'center',
        style: {
          text: 'No keyword trend data available',
          fill: chartColors.textMuted,
          fontSize: 12,
        },
      },
    }
  }

  return {
    ...baseOptions,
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
    series: filteredSeries.value.map((series) => ({
      name: series.keyword,
      type: 'line',
      data: series.data,
      smooth: 0.35,
      symbol: 'none',
      lineStyle: {
        width: 2,
        color: keywordColors.value.get(series.keyword),
      },
      itemStyle: {
        color: keywordColors.value.get(series.keyword),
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
          <h3 class="text-sm font-medium uppercase text-primary">Keyword Trends</h3>
          <button
            @click="showHelp = true"
            class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
            aria-label="Learn more about this chart"
          >
            <HelpCircle :size="14" />
          </button>
        </div>
        <p class="text-xs text-tertiary mt-1">Top keywords tracked over time</p>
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
            trendRange === option.id ? 'text-mint bg-mint/10' : ' hover:text-white hover:scale-105',
          ]"
        >
          {{ option.label }}
        </button>
      </div>
    </div>

    <BaseChart :option="chartOption" height="260px" />

    <div class="flex flex-wrap gap-2 mt-4">
      <button
        v-for="series in props.series"
        :key="series.keyword"
        @click="toggleKeyword(series.keyword)"
        class="flex items-center gap-2 px-2.5 py-1 rounded-full border text-[11px] transition-all"
        :class="
          activeKeywords.includes(series.keyword)
            ? 'border-strata-700 text-primary bg-strata-800/40'
            : 'border-strata-800 text-tertiary opacity-60'
        "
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
      description="Track how frequently the top keywords appear over time."
      :how-to-use="[
        'Use the range selector to zoom into recent activity',
        'Click a keyword pill to isolate or compare lines',
        'Hover on the chart for exact counts by day',
      ]"
      data-source="Keywords are extracted from search results and aggregated into time buckets."
      @close="showHelp = false"
    />
  </div>
</template>
