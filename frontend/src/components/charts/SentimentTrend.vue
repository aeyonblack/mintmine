<script setup lang="ts">
/**
 * SentimentTrend - Clean stacked area chart showing sentiment distribution
 * Interactive bands for filtering by positive/neutral/negative sentiment
 */
import { ref, computed } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  gradients,
  getBaseChartOptions,
  getAxisOptions,
  formatChartDate,
} from '@/composables/useChartConfig'
import type { TrendDataPoint } from '@/mocks/canvasMocks'
import type { Sentiment } from '@/stores/canvasFilters'
import type { EChartsOption } from 'echarts'
import { HelpCircle } from 'lucide-vue-next'

const props = defineProps<{
  data: TrendDataPoint[]
  selectedSentiments: Sentiment[]
}>()

const emit = defineEmits<{
  (e: 'sentimentToggled', sentiment: Sentiment): void
}>()

// Help panel state
const showHelp = ref(false)

// Calculate totals for the stats display
const sentimentTotals = computed(() => {
  const totals = props.data.reduce(
    (acc, d) => ({
      positive: acc.positive + d.positive,
      neutral: acc.neutral + d.neutral,
      negative: acc.negative + d.negative,
    }),
    { positive: 0, neutral: 0, negative: 0 },
  )
  const total = totals.positive + totals.neutral + totals.negative
  return {
    ...totals,
    total,
    positivePercent: total > 0 ? Math.round((totals.positive / total) * 100) : 0,
    neutralPercent: total > 0 ? Math.round((totals.neutral / total) * 100) : 0,
    negativePercent: total > 0 ? Math.round((totals.negative / total) * 100) : 0,
  }
})

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  const axisOptions = getAxisOptions()

  const dates = props.data.map((d) => d.date)

  return {
    ...baseOptions,
    grid: {
      left: 8,
      right: 8,
      top: 16,
      bottom: 24,
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      data: dates,
      ...axisOptions.xAxis,
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 10,
        formatter: (value: string) => formatChartDate(value),
        interval: Math.floor(dates.length / 5),
      },
      boundaryGap: false,
    },
    yAxis: {
      type: 'value',
      ...axisOptions.yAxis,
      axisLabel: {
        show: false,
      },
      splitLine: {
        show: false,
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
        const p = params as Array<{
          axisValue: string
          seriesName: string
          value: number
          color: string
        }>
        if (!Array.isArray(p) || !p[0]) return ''
        const date = formatChartDate(p[0].axisValue)
        const total = p.reduce((sum, item) => sum + (item.value || 0), 0)

        let html = `<div style="font-weight: 500; margin-bottom: 8px;">${date}</div>`
        // Reverse order for tooltip (positive first)
        ;[...p].reverse().forEach((item) => {
          const percentage = total > 0 ? Math.round((item.value / total) * 100) : 0
          html += `
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
              <span style="background: ${item.color}; width: 8px; height: 8px; border-radius: 50%;"></span>
              <span style="color: ${chartColors.textSecondary};">${item.seriesName}</span>
              <span style="font-weight: 600; margin-left: auto;">${item.value} <span style="color: ${chartColors.textMuted}; font-weight: 400;">(${percentage}%)</span></span>
            </div>
          `
        })
        return html
      },
    },
    series: [
      {
        name: 'Negative',
        type: 'line',
        stack: 'sentiment',
        data: props.data.map((d) => d.negative),
        smooth: 0.3,
        symbol: 'none',
        lineStyle: {
          width: 0,
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(244, 63, 94, 0.85)' }, // Rose
              { offset: 1, color: 'rgba(244, 63, 94, 0.1)' },
            ],
          },
          opacity:
            props.selectedSentiments.includes('negative') || props.selectedSentiments.length === 0
              ? 1
              : 0.25,
          shadowBlur:
            props.selectedSentiments.includes('negative') || props.selectedSentiments.length === 0
              ? 12
              : 0,
          shadowColor: 'rgba(244, 63, 94, 0.4)',
        },
        itemStyle: {
          color: '#f43f5e',
        },
      },
      {
        name: 'Neutral',
        type: 'line',
        stack: 'sentiment',
        data: props.data.map((d) => d.neutral),
        smooth: 0.3,
        symbol: 'none',
        lineStyle: {
          width: 0,
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(139, 92, 246, 0.85)' }, // Violet
              { offset: 1, color: 'rgba(139, 92, 246, 0.1)' },
            ],
          },
          opacity:
            props.selectedSentiments.includes('neutral') || props.selectedSentiments.length === 0
              ? 1
              : 0.25,
          shadowBlur:
            props.selectedSentiments.includes('neutral') || props.selectedSentiments.length === 0
              ? 12
              : 0,
          shadowColor: 'rgba(139, 92, 246, 0.4)',
        },
        itemStyle: {
          color: '#8b5cf6',
        },
      },
      {
        name: 'Positive',
        type: 'line',
        stack: 'sentiment',
        data: props.data.map((d) => d.positive),
        smooth: 0.3,
        symbol: 'none',
        lineStyle: {
          width: 0,
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(16, 185, 129, 0.85)' }, // Emerald
              { offset: 1, color: 'rgba(16, 185, 129, 0.1)' },
            ],
          },
          opacity:
            props.selectedSentiments.includes('positive') || props.selectedSentiments.length === 0
              ? 1
              : 0.25,
          shadowBlur:
            props.selectedSentiments.includes('positive') || props.selectedSentiments.length === 0
              ? 12
              : 0,
          shadowColor: 'rgba(16, 185, 129, 0.4)',
        },
        itemStyle: {
          color: '#10b981',
        },
      },
    ],
  }
})
</script>

<template>
  <div class="sentiment-trend">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div>
        <div class="flex items-center gap-2">
          <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
            Sentiment Distribution
          </h3>
          <button
            @click="showHelp = true"
            class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
            aria-label="Learn more about this chart"
          >
            <HelpCircle :size="14" />
          </button>
        </div>
        <p class="text-xs text-tertiary mt-1">Emotional tone of results over time</p>
      </div>
    </div>

    <!-- Sentiment Toggle Pills -->
    <div class="flex items-center gap-3 mb-4">
      <button
        @click="emit('sentimentToggled', 'positive')"
        class="flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium transition-all"
        :class="[
          selectedSentiments.includes('positive')
            ? 'bg-emerald-500/20 text-emerald-400 ring-1 ring-emerald-500/50 shadow-lg shadow-emerald-500/20'
            : 'text-secondary hover:text-primary hover:bg-strata-800',
        ]"
      >
        <span
          class="w-2.5 h-2.5 rounded-full bg-emerald-500"
          :style="{
            boxShadow: selectedSentiments.includes('positive')
              ? '0 0 8px rgba(16, 185, 129, 0.6)'
              : 'none',
          }"
        ></span>
        Positive
        <span class="text-tertiary font-semibold">{{ sentimentTotals.positivePercent }}%</span>
      </button>

      <button
        @click="emit('sentimentToggled', 'neutral')"
        class="flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium transition-all"
        :class="[
          selectedSentiments.includes('neutral')
            ? 'bg-violet-500/20 text-violet-400 ring-1 ring-violet-500/50 shadow-lg shadow-violet-500/20'
            : 'text-secondary hover:text-primary hover:bg-strata-800',
        ]"
      >
        <span
          class="w-2.5 h-2.5 rounded-full bg-violet-500"
          :style="{
            boxShadow: selectedSentiments.includes('neutral')
              ? '0 0 8px rgba(139, 92, 246, 0.6)'
              : 'none',
          }"
        ></span>
        Neutral
        <span class="text-tertiary font-semibold">{{ sentimentTotals.neutralPercent }}%</span>
      </button>

      <button
        @click="emit('sentimentToggled', 'negative')"
        class="flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium transition-all"
        :class="[
          selectedSentiments.includes('negative')
            ? 'bg-rose-500/20 text-rose-400 ring-1 ring-rose-500/50 shadow-lg shadow-rose-500/20'
            : 'text-secondary hover:text-primary hover:bg-strata-800',
        ]"
      >
        <span
          class="w-2.5 h-2.5 rounded-full bg-rose-500"
          :style="{
            boxShadow: selectedSentiments.includes('negative')
              ? '0 0 8px rgba(244, 63, 94, 0.6)'
              : 'none',
          }"
        ></span>
        Negative
        <span class="text-tertiary font-semibold">{{ sentimentTotals.negativePercent }}%</span>
      </button>
    </div>

    <!-- Chart -->
    <BaseChart :option="chartOption" height="200px" />

    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Sentiment Distribution"
      description="This chart shows how the emotional tone of results is distributed over time. Positive sentiment (green) includes praise, satisfaction, and recommendations. Neutral (gray) covers factual statements. Negative (red) captures complaints, frustrations, and pain points - which are often the most valuable for identifying opportunities."
      :how-to-use="[
        'Click the sentiment pills above the chart to filter results by that sentiment',
        'Multiple sentiments can be selected at once',
        'Hover over the chart to see exact counts for each day',
        'Rising negative sentiment often indicates emerging problems worth solving',
      ]"
      data-source="Sentiment is detected using natural language processing on the text content. For app store reviews, star ratings are also factored in (1-2 stars = negative, 3 = neutral, 4-5 = positive)."
      @close="showHelp = false"
    />
  </div>
</template>
