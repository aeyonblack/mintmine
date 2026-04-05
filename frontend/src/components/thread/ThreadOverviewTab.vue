<script setup lang="ts">
/**
 * ThreadOverviewTab - Overview of thread insights
 *
 * Matches canvas visual hierarchy with title + help button + subtitle pattern.
 * Uses radial sentiment chart and purple bar graph for keywords.
 */
import { ref, computed } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { PieChart, BarChart } from 'echarts/charts'
import { CanvasRenderer } from 'echarts/renderers'
import { TooltipComponent, LegendComponent, GridComponent } from 'echarts/components'
import type { EChartsOption } from 'echarts'
import { HelpCircle, SmilePlus, Minus, Frown } from 'lucide-vue-next'
import ChartHelpPanel from '@/components/charts/ChartHelpPanel.vue'
import { getBaseChartOptions, chartColors } from '@/composables/useChartConfig'
import type { ThreadSentiment, ThreadKeyword } from '@/types/threadInsights'

// Register ECharts components
use([CanvasRenderer, PieChart, BarChart, TooltipComponent, LegendComponent, GridComponent])

const props = defineProps<{
  sentiment: ThreadSentiment
  keywords: ThreadKeyword[]
  aiSummary: string | null
  commentCount: number
}>()

// Help panel states
const showSentimentHelp = ref(false)
const showKeywordsHelp = ref(false)

// Sentiment calculations
const total = computed(
  () => props.sentiment.positive + props.sentiment.neutral + props.sentiment.negative,
)

// Radial pie chart for sentiment - LARGE centered
const sentimentChartOption = computed<EChartsOption>(() => {
  const base = getBaseChartOptions()

  if (total.value === 0) {
    return {
      ...base,
      graphic: {
        type: 'text',
        left: 'center',
        top: 'center',
        style: {
          text: 'No data',
          fill: chartColors.textMuted,
          fontSize: 14,
        },
      },
    }
  }

  return {
    ...base,
    tooltip: {
      trigger: 'item',
      backgroundColor: chartColors.surface,
      borderColor: chartColors.border,
      borderWidth: 1,
      textStyle: {
        color: chartColors.textPrimary,
        fontSize: 12,
      },
      formatter: (params: unknown) => {
        const p = params as { name: string; value: number; percent: number }
        return `<div style="font-weight: 600; font-size: 14px;">${p.name}</div>
                <div style="margin-top: 4px;">${p.value} comments (${p.percent?.toFixed(0) || 0}%)</div>`
      },
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['50%', '50%'],
        avoidLabelOverlap: true,
        itemStyle: {
          borderRadius: 8,
          borderColor: chartColors.background,
          borderWidth: 4,
        },
        label: {
          show: false,
        },
        emphasis: {
          scale: true,
          scaleSize: 12,
          itemStyle: {
            shadowBlur: 24,
            shadowColor: 'rgba(0, 0, 0, 0.4)',
          },
        },
        data: [
          {
            value: props.sentiment.positive,
            name: 'Positive',
            itemStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 1,
                y2: 1,
                colorStops: [
                  { offset: 0, color: '#4ade80' },
                  { offset: 1, color: '#16a34a' },
                ],
              },
              shadowBlur: 16,
              shadowColor: 'rgba(34, 197, 94, 0.5)',
            },
          },
          {
            value: props.sentiment.neutral,
            name: 'Neutral',
            itemStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 1,
                y2: 1,
                colorStops: [
                  { offset: 0, color: '#a78bfa' },
                  { offset: 1, color: '#7c3aed' },
                ],
              },
              shadowBlur: 16,
              shadowColor: 'rgba(139, 92, 246, 0.5)',
            },
          },
          {
            value: props.sentiment.negative,
            name: 'Negative',
            itemStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 1,
                y2: 1,
                colorStops: [
                  { offset: 0, color: '#f87171' },
                  { offset: 1, color: '#dc2626' },
                ],
              },
              shadowBlur: 16,
              shadowColor: 'rgba(239, 68, 68, 0.5)',
            },
          },
        ],
      },
    ],
  }
})

// Top 5 keywords for bar chart
const topKeywords = computed(() => props.keywords.slice(0, 5))

// Purple bar chart for keywords - thicker bars matching VolumeSignalChart
const keywordsChartOption = computed<EChartsOption>(() => {
  const base = getBaseChartOptions()

  if (topKeywords.value.length === 0) {
    return {
      ...base,
      graphic: {
        type: 'text',
        left: 'center',
        top: 'center',
        style: {
          text: 'No keywords',
          fill: chartColors.textMuted,
          fontSize: 12,
        },
      },
    }
  }

  const keywords = [...topKeywords.value].reverse().map((k) => k.word)
  const counts = [...topKeywords.value].reverse().map((k) => k.count)
  const keywordData = [...topKeywords.value].reverse()

  return {
    ...base,
    grid: {
      left: 8,
      right: 24,
      top: 8,
      bottom: 8,
      containLabel: true,
    },
    xAxis: {
      type: 'value',
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { show: false },
      splitLine: { show: false },
    },
    yAxis: {
      type: 'category',
      data: keywords,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: chartColors.textSecondary,
        fontSize: 11,
        fontFamily: "'JetBrains Mono', monospace",
      },
      inverse: false,
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: chartColors.surface,
      borderColor: chartColors.border,
      borderWidth: 1,
      textStyle: {
        color: chartColors.textPrimary,
        fontSize: 12,
      },
      formatter: (params: unknown) => {
        const p = params as Array<{ dataIndex: number; value: number; name: string }>
        if (!Array.isArray(p) || !p[0]) return ''
        const idx = p[0].dataIndex
        const keyword = keywordData[idx]
        if (!keyword) return ''

        return `
          <div style="font-weight: 600; font-size: 14px; margin-bottom: 8px;">${keyword.word}</div>
          <div style="display: flex; justify-content: space-between; gap: 24px; margin-bottom: 4px;">
            <span style="color: ${chartColors.textSecondary};">Frequency</span>
            <span style="font-weight: 600;">${keyword.count} mentions</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px; margin-bottom: 4px;">
            <span style="color: ${chartColors.textSecondary};">Relevance</span>
            <span style="font-weight: 600;">${keyword.relevance}%</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Category</span>
            <span style="font-weight: 600; text-transform: capitalize;">${keyword.category}</span>
          </div>
        `
      },
    },
    series: [
      {
        type: 'bar',
        data: counts,
        barWidth: '60%',
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 1,
            y2: 0,
            colorStops: [
              { offset: 0, color: 'rgba(139, 92, 246, 0.85)' },
              { offset: 1, color: 'rgba(139, 92, 246, 0.4)' },
            ],
          },
          shadowBlur: 12,
          shadowColor: 'rgba(139, 92, 246, 0.5)',
        },
        animationDuration: 800,
        animationEasing: 'cubicOut',
        emphasis: {
          focus: 'self',
          scale: 1.05,
          itemStyle: {
            borderWidth: 2,
            borderColor: 'rgba(139, 92, 246, 0.8)',
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 1,
              y2: 0,
              colorStops: [
                { offset: 0, color: 'rgba(167, 139, 250, 1)' },
                { offset: 0.5, color: 'rgba(139, 92, 246, 1)' },
                { offset: 1, color: 'rgba(124, 58, 237, 0.9)' },
              ],
            },
            shadowBlur: 32,
            shadowColor: 'rgba(139, 92, 246, 0.9)',
            shadowOffsetX: 0,
            shadowOffsetY: 0,
          },
          label: {
            show: true,
            fontSize: 11,
            fontWeight: 'bold',
            color: chartColors.textPrimary,
          },
        },
        label: {
          show: true,
          position: 'right',
          color: chartColors.textMuted,
          fontSize: 10,
          fontFamily: "'JetBrains Mono', monospace",
        },
      },
    ],
  }
})

// Sentiment percentages for legend
const positivePercent = computed(() =>
  total.value > 0 ? Math.round((props.sentiment.positive / total.value) * 100) : 0,
)
const neutralPercent = computed(() =>
  total.value > 0 ? Math.round((props.sentiment.neutral / total.value) * 100) : 0,
)
const negativePercent = computed(() =>
  total.value > 0 ? Math.round((props.sentiment.negative / total.value) * 100) : 0,
)

// Whether summary is available (needs 10+ comments)
const showSummary = computed(() => props.commentCount >= 10 && props.aiSummary)
</script>

<template>
  <div class="thread-overview-tab forum-font">
    <!-- Section 1: Sentiment Distribution -->
    <section class="mb-10">
      <!-- Header -->
      <div class="mb-4">
        <div class="flex items-center gap-2">
          <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
            Sentiment Distribution
          </h3>
          <button
            @click="showSentimentHelp = true"
            class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
            aria-label="Learn more about sentiment"
          >
            <HelpCircle :size="14" />
          </button>
        </div>
        <p class="text-[13px] text-tertiary mt-1">Emotional tone of comments in this thread</p>
      </div>

      <!-- Large Centered Chart -->
      <div class="flex justify-center">
        <div class="w-56 h-56">
          <VChart :option="sentimentChartOption" autoresize class="w-full h-full" />
        </div>
      </div>

      <!-- Horizontal Legend with Emoji Icons -->
      <div class="flex items-center justify-center gap-6 mt-4">
        <!-- Positive -->
        <div class="flex items-center gap-2 px-4 py-2 rounded-xl border-green-500/20">
          <div
            class="w-9 h-9 rounded-full bg-green-500/20 flex items-center justify-center"
            style="filter: drop-shadow(0 0 6px rgba(34, 197, 94, 0.6))"
          >
            <SmilePlus :size="20" class="text-green-400" />
          </div>
          <div class="flex flex-col">
            <span class="text-[10px] uppercase font-bold tracking-wide text-green-400/80"
              >Positive</span
            >
            <span class="text-sm font-bold text-green-400">{{ positivePercent }}%</span>
          </div>
        </div>

        <!-- Neutral -->
        <div class="flex items-center gap-2 px-4 py-2 rounded-xl border-violet-500/20">
          <div
            class="w-9 h-9 rounded-full bg-violet-500/20 flex items-center justify-center"
            style="filter: drop-shadow(0 0 6px rgba(139, 92, 246, 0.6))"
          >
            <Minus :size="20" class="text-violet-400" />
          </div>
          <div class="flex flex-col">
            <span class="text-[10px] uppercase font-bold tracking-wide text-violet-400/80"
              >Neutral</span
            >
            <span class="text-sm font-bold text-violet-400">{{ neutralPercent }}%</span>
          </div>
        </div>

        <!-- Negative -->
        <div class="flex items-center gap-2 px-4 py-2 rounded-xl border-red-500/20">
          <div
            class="w-9 h-9 rounded-full bg-red-500/20 flex items-center justify-center"
            style="filter: drop-shadow(0 0 6px rgba(239, 68, 68, 0.6))"
          >
            <Frown :size="20" class="text-red-400" />
          </div>
          <div class="flex flex-col">
            <span class="text-[10px] uppercase font-bold tracking-wide text-red-400/80"
              >Negative</span
            >
            <span class="text-sm font-bold text-red-400">{{ negativePercent }}%</span>
          </div>
        </div>
      </div>

      <!-- Help Panel -->
      <ChartHelpPanel
        :open="showSentimentHelp"
        title="Sentiment Distribution"
        description="This chart shows the emotional breakdown of comments in this thread. Positive sentiment includes praise and satisfaction. Neutral covers factual statements. Negative captures complaints and frustrations."
        :how-to-use="[
          'Green indicates positive mentions',
          'Purple represents neutral statements',
          'Red highlights pain points and complaints',
        ]"
        data-source="Sentiment is analyzed using natural language processing on comment text."
        @close="showSentimentHelp = false"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700 to-transparent mb-10"></div>

    <!-- Section 2: Trending Topics -->
    <section class="mb-10">
      <!-- Header -->
      <div class="mb-4">
        <div class="flex items-center gap-2">
          <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
            Trending Topics
          </h3>
          <button
            @click="showKeywordsHelp = true"
            class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
            aria-label="Learn more about topics"
          >
            <HelpCircle :size="14" />
          </button>
        </div>
        <p class="text-[13px] text-tertiary mt-1">Most mentioned terms in thread comments</p>
      </div>

      <!-- Bar Chart -->
      <div class="h-48 cursor-pointer">
        <VChart :option="keywordsChartOption" autoresize class="w-full h-full" />
      </div>

      <!-- Help Panel -->
      <ChartHelpPanel
        :open="showKeywordsHelp"
        title="Trending Topics"
        description="This chart shows the most frequently mentioned terms extracted from comments in this thread. Higher counts indicate topics that resonate most with the community."
        :how-to-use="[
          'Bar length indicates total mentions',
          'Hover to see frequency, relevance score, and category',
          'Use these to identify key discussion themes',
        ]"
        data-source="Keywords are extracted using TF-IDF and semantic analysis on comment text."
        @close="showKeywordsHelp = false"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700 to-transparent mb-10"></div>

    <!-- Section 3: Thread Summary -->
    <section>
      <!-- Header -->
      <div class="mb-4">
        <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">Thread Summary</h3>
        <p class="text-[13px] text-tertiary mt-1">Key takeaways from the discussion</p>
      </div>

      <!-- Summary Content -->
      <div v-if="showSummary" class="pl-4 border-l-2 border-strata-700">
        <blockquote class="text-[15px] text-secondary leading-[1.72] italic">
          {{ aiSummary }}
        </blockquote>
      </div>
      <p v-else class="text-[13px] text-tertiary italic">
        <span v-if="commentCount < 10">
          Summary requires at least 10 comments ({{ commentCount }} available)
        </span>
        <span v-else>Summary not available for this thread</span>
      </p>
    </section>
  </div>
</template>

<style scoped>
.forum-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  font-size: 0.96em;
  letter-spacing: -0.01em;
}
</style>
