<script setup lang="ts">
/**
 * KeywordBubbleChart - Scatter/bubble chart showing keywords by frequency and relevance
 *
 * OPTIMIZATIONS:
 * - Keyword positions and labels are computed ONCE when data/filter changes
 * - Selection changes only update visual styling (colors, opacity)
 * - No recomputation of the map structure when clicking bubbles
 *
 * FEATURES:
 * - Toggle: Switch between All/Single Words/Phrases views
 * - Zoom: Scroll wheel or pinch to zoom
 * - Pan: Click and drag to pan when zoomed
 * - Double-click to reset zoom
 */
import { ref, computed } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
} from '@/composables/useChartConfig'
import type { Keyword } from '@/mocks/keywordsMocks'
import type { EChartsOption } from 'echarts'
import { HelpCircle, ZoomIn } from 'lucide-vue-next'

const props = defineProps<{
  data: Keyword[]
  selectedKeywords: string[]
}>()

const emit = defineEmits<{
  (e: 'keywordToggled', keywordId: string, keywordWord: string): void
}>()

// Help panel state
const showHelp = ref(false)

// Keyword filter toggle: 'all' | 'single' | 'phrases'
type KeywordFilterType = 'all' | 'single' | 'phrases'
const keywordFilter = ref<KeywordFilterType>('all')

// Accent color for Keywords tab - warm amber
const accentColor = '#f59e0b'
const accentColorRgba = 'rgba(245, 158, 11, 0.7)'

// Category colors
const categoryColors: Record<string, string> = {
  feature: '#10b981', // Emerald
  pain: '#f43f5e', // Rose
  general: '#64748b', // Slate
  competitor: '#8b5cf6', // Violet
}

/**
 * Count words in a keyword phrase
 */
function getWordCount(word: string): number {
  return word.trim().split(/\s+/).length
}

/**
 * Check if keyword is a single word
 */
function isSingleWord(keyword: Keyword): boolean {
  return getWordCount(keyword.word) === 1
}

/**
 * Check if keyword is a phrase (2+ words)
 */
function isPhrase(keyword: Keyword): boolean {
  return getWordCount(keyword.word) >= 2
}

/**
 * Filter data based on current toggle selection
 */
const filteredData = computed(() => {
  if (!props.data || props.data.length === 0) return []

  switch (keywordFilter.value) {
    case 'single':
      return props.data.filter(isSingleWord)
    case 'phrases':
      return props.data.filter(isPhrase)
    default:
      return props.data
  }
})

// Check if keyword is selected
function isSelected(keywordId: string): boolean {
  return props.selectedKeywords.includes(keywordId)
}

// Truncate keyword for display
function truncateKeyword(word: string, maxLen: number = 12): string {
  if (word.length <= maxLen) return word
  return word.slice(0, maxLen - 1) + '…'
}

/**
 * STATIC keyword layout - computed when filteredData changes
 * This determines positions and label visibility (expensive computation)
 * Selection changes do NOT trigger this recomputation
 */
const staticKeywordLayout = computed(() => {
  if (filteredData.value.length === 0) return []

  // Sort by combined score to prioritize important keywords for label visibility
  const sorted = [...filteredData.value].sort((a, b) => {
    const scoreA = a.count * (a.relevance / 100)
    const scoreB = b.count * (b.relevance / 100)
    return scoreB - scoreA
  })

  const maxCount = Math.max(...filteredData.value.map((d) => d.count), 1)
  const maxRelevance = 100

  // Track occupied zones for smart label placement
  const occupiedZones: Array<{ x: number; y: number }> = []
  const minDistanceX = 0.08
  const minDistanceY = 0.12

  return sorted.map((keyword, index) => {
    const normX = keyword.relevance / maxRelevance
    const normY = keyword.count / maxCount

    const isTooClose = occupiedZones.some((zone) => {
      const distX = Math.abs(normX - zone.x)
      const distY = Math.abs(normY - zone.y)
      return distX < minDistanceX && distY < minDistanceY
    })

    // Show label for top 5 always, or top 15 if not too close
    const showLabel = index < 5 || (index < 15 && !isTooClose)

    if (showLabel) {
      occupiedZones.push({ x: normX, y: normY })
    }

    return {
      ...keyword,
      showLabel,
      truncatedWord: truncateKeyword(keyword.word, 14),
    }
  })
})

// Max count for sizing (based on filtered data for proper scaling)
const maxCount = computed(() => {
  if (filteredData.value.length === 0) return 1
  return Math.max(...filteredData.value.map((d) => d.count), 1)
})

/**
 * Chart option - the series data references staticKeywordLayout
 * Visual styles are computed inline based on selectedKeywords
 */
const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()

  // Handle empty data
  if (filteredData.value.length === 0) {
    const emptyMessage = keywordFilter.value === 'phrases'
      ? 'No keyword phrases found'
      : keywordFilter.value === 'single'
        ? 'No single-word keywords found'
        : 'No keywords found'

    return {
      ...baseOptions,
      graphic: {
        type: 'text',
        left: 'center',
        top: 'center',
        style: {
          text: emptyMessage,
          fill: chartColors.textMuted,
          fontSize: 14,
        },
      },
    }
  }

  const hasSelection = props.selectedKeywords.length > 0

  return {
    ...baseOptions,
    grid: {
      left: 55,
      right: 20,
      top: 20,
      bottom: 60,
      containLabel: false,
    },
    // Zoom controls - inside chart area
    dataZoom: [
      {
        type: 'inside',
        xAxisIndex: 0,
        filterMode: 'none',
        zoomOnMouseWheel: true,
        moveOnMouseMove: true,
        moveOnMouseWheel: false,
      },
      {
        type: 'inside',
        yAxisIndex: 0,
        filterMode: 'none',
        zoomOnMouseWheel: true,
        moveOnMouseMove: true,
        moveOnMouseWheel: false,
      },
      // Slider zoom for X axis
      {
        type: 'slider',
        xAxisIndex: 0,
        filterMode: 'none',
        height: 20,
        bottom: 10,
        borderColor: 'transparent',
        backgroundColor: 'rgba(148, 163, 184, 0.1)',
        fillerColor: 'rgba(245, 158, 11, 0.2)',
        handleStyle: {
          color: accentColor,
          borderColor: accentColor,
        },
        moveHandleStyle: {
          color: accentColor,
        },
        textStyle: {
          color: chartColors.textMuted,
          fontSize: 9,
        },
        brushSelect: false,
      },
    ],
    xAxis: {
      type: 'value',
      name: 'Relevance',
      nameLocation: 'center',
      nameGap: 25,
      nameTextStyle: {
        color: chartColors.textMuted,
        fontSize: 11,
      },
      min: 0,
      max: 100,
      axisLine: { show: false },
      axisTick: { show: false },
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
    yAxis: {
      type: 'value',
      name: 'Documents',
      nameLocation: 'center',
      nameGap: 40,
      nameTextStyle: {
        color: chartColors.textMuted,
        fontSize: 11,
      },
      min: 0,
      axisLine: { show: false },
      axisTick: { show: false },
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
      trigger: 'item',
      backgroundColor: chartColors.surface,
      borderColor: chartColors.border,
      borderWidth: 1,
      textStyle: {
        color: chartColors.textPrimary,
        fontSize: 12,
      },
      formatter: (params: unknown) => {
        const p = params as { data: { keyword: Keyword } }
        const keyword = p.data?.keyword
        if (!keyword) return ''

        const trendIcon = keyword.trend === 'up' ? '↑' : keyword.trend === 'down' ? '↓' : '→'
        const trendColor = keyword.trend === 'up' ? '#10b981' : keyword.trend === 'down' ? '#f43f5e' : '#64748b'
        const selected = isSelected(keyword.id)
        const selectedBadge = selected ? '<span style="color: #f59e0b; font-size: 10px;">● Selected</span>' : ''
        const totalOccurrences = keyword.total_occurrences || keyword.count
        const wordCount = getWordCount(keyword.word)
        const typeLabel = wordCount === 1 ? 'Single word' : `${wordCount}-word phrase`

        return `
          <div style="font-weight: 600; margin-bottom: 8px;">${keyword.word} ${selectedBadge}</div>
          <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
            <div style="width: 8px; height: 8px; border-radius: 2px; background: ${categoryColors[keyword.category]};"></div>
            <span style="color: ${chartColors.textSecondary}; text-transform: capitalize;">${keyword.category}</span>
            <span style="color: ${chartColors.textMuted}; font-size: 10px;">· ${typeLabel}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Documents</span>
            <span style="font-weight: 600;">${keyword.count}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Total Mentions</span>
            <span style="font-weight: 600;">${totalOccurrences}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Relevance</span>
            <span style="font-weight: 600;">${keyword.relevance}%</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Trend</span>
            <span style="font-weight: 600; color: ${trendColor};">${trendIcon} ${keyword.trend}</span>
          </div>
          <div style="margin-top: 8px; font-size: 10px; color: ${chartColors.textMuted};">Click to ${selected ? 'deselect' : 'filter results'}</div>
        `
      },
    },
    series: [
      {
        type: 'scatter',
        symbolSize: (data: { value: number[] } | number[]) => {
          const values = Array.isArray(data) ? data : data.value
          const count = values[1] ?? 0
          // Scale relative to current filtered max for proper sizing
          return Math.max(12, Math.min(50, (count / maxCount.value) * 50))
        },
        // Map static layout to chart data, apply visual styles based on selection
        data: staticKeywordLayout.value.map((k) => {
          const selected = isSelected(k.id)
          return {
            value: [k.relevance, k.count],
            keyword: k,
            itemStyle: {
              color: selected ? accentColor : categoryColors[k.category] || accentColorRgba,
              opacity: !hasSelection || selected ? 0.85 : 0.3,
              borderColor: selected ? accentColor : 'transparent',
              borderWidth: selected ? 2 : 0,
              shadowBlur: selected ? 10 : 0,
              shadowColor: selected ? 'rgba(245, 158, 11, 0.5)' : 'transparent',
            },
            label: {
              show: k.showLabel || selected, // Always show label for selected
              position: 'top',
              formatter: k.truncatedWord,
              fontSize: 10,
              color: selected ? accentColor : chartColors.textSecondary,
              fontWeight: selected ? 'bold' : 'normal',
              distance: 5,
            },
          }
        }),
        emphasis: {
          itemStyle: {
            opacity: 1,
            borderColor: accentColor,
            borderWidth: 2,
          },
          label: {
            show: true,
          },
        },
      },
    ],
  }
})

function handleChartClick(params: unknown) {
  const p = params as { data?: { keyword: Keyword } }
  if (p.data?.keyword) {
    emit('keywordToggled', p.data.keyword.id, p.data.keyword.word)
  }
}

// Stats - computed from original data (shows totals)
const stats = computed(() => {
  const trendingUp = props.data.filter((k) => k.trend === 'up').length
  const total = props.data.length
  const singleCount = props.data.filter(isSingleWord).length
  const phraseCount = props.data.filter(isPhrase).length
  const filteredCount = filteredData.value.length
  return { trendingUp, total, singleCount, phraseCount, filteredCount }
})

// Filter toggle options
const filterOptions: { value: KeywordFilterType; label: string }[] = [
  { value: 'all', label: 'All' },
  { value: 'single', label: 'Single Words' },
  { value: 'phrases', label: 'Phrases' },
]
</script>

<template>
  <div class="keyword-bubble-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-3">
      <div class="flex items-center gap-2">
        <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
          Keyword Map
        </h3>
        <button
          @click="showHelp = true"
          class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
          aria-label="Learn more about this chart"
        >
          <HelpCircle :size="14" />
        </button>
      </div>

      <!-- Stats -->
      <div class="flex items-center gap-4">
        <div class="flex items-center gap-1.5 text-tertiary text-[10px]">
          <ZoomIn :size="12" />
          <span>Scroll to zoom</span>
        </div>
        <div class="text-right">
          <div class="text-lg font-bold text-primary">{{ stats.filteredCount }}</div>
          <div class="text-[10px] text-tertiary">
            {{ keywordFilter === 'all' ? 'Keywords' : keywordFilter === 'single' ? 'Single' : 'Phrases' }}
          </div>
        </div>
        <div class="text-right">
          <div class="text-lg font-bold text-amber-400">{{ stats.trendingUp }}</div>
          <div class="text-[10px] text-tertiary">Trending Up</div>
        </div>
      </div>
    </div>

    <!-- Filter Toggle + Category Legend Row -->
    <div class="flex items-center justify-between mb-4">
      <!-- Filter Toggle -->
      <div class="inline-flex rounded-lg bg-strata-800/50 p-0.5">
        <button
          v-for="option in filterOptions"
          :key="option.value"
          @click="keywordFilter = option.value"
          :class="[
            'px-3 py-1.5 text-xs font-medium rounded-md transition-all',
            keywordFilter === option.value
              ? 'bg-amber-500/20 text-amber-400 shadow-sm'
              : 'text-tertiary hover:text-secondary hover:bg-strata-700/50'
          ]"
        >
          {{ option.label }}
          <span
            v-if="option.value !== 'all'"
            class="ml-1 opacity-60"
          >
            ({{ option.value === 'single' ? stats.singleCount : stats.phraseCount }})
          </span>
        </button>
      </div>

      <!-- Category Legend -->
      <div class="flex items-center gap-3">
        <div v-for="(color, category) in categoryColors" :key="category" class="flex items-center gap-1.5">
          <div class="w-2 h-2 rounded-full" :style="{ backgroundColor: color }" />
          <span class="text-[10px] text-tertiary capitalize">{{ category }}</span>
        </div>
      </div>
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
      title="Keyword Map"
      description="This bubble chart shows keywords extracted from ALL search results, plotted by relevance (x-axis) and document frequency (y-axis). Bubble size indicates how many documents mention the keyword."
      :how-to-use="[
        'Toggle between All, Single Words, or Phrases using the filter buttons',
        'Single words are often broader terms; Phrases are more specific and actionable',
        'Each view scales bubble sizes independently for better visibility',
        'Scroll wheel to zoom into clustered areas',
        'Drag the slider below to pan horizontally',
        'Click any bubble to filter results by that keyword',
        'Hover to see full details including total mentions',
      ]"
      data-source="Keywords are extracted using NLP analysis of post content and weighted by semantic relevance to the corpus."
      @close="showHelp = false"
    />
  </div>
</template>
