<script setup lang="ts">
/**
 * KeywordBubbleChart - Scatter/bubble chart showing keywords by frequency and relevance
 * Unique visualization for keyword analysis - bubbles sized by count, positioned by relevance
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
import { HelpCircle, TrendingUp, TrendingDown, Minus } from 'lucide-vue-next'

const props = defineProps<{
  data: Keyword[]
  selectedKeywords: string[]
}>()

const emit = defineEmits<{
  (e: 'keywordToggled', keywordId: string): void
}>()

// Help panel state
const showHelp = ref(false)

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

// Check if keyword is selected
function isSelected(keywordId: string): boolean {
  return props.selectedKeywords.includes(keywordId)
}

// Get trend icon component
function getTrendIcon(trend: string) {
  switch (trend) {
    case 'up': return TrendingUp
    case 'down': return TrendingDown
    default: return Minus
  }
}

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  const maxCount = Math.max(...props.data.map((d) => d.count))
  
  return {
    ...baseOptions,
    grid: {
      left: 50,
      right: 20,
      top: 20,
      bottom: 40,
      containLabel: false,
    },
    xAxis: {
      type: 'value',
      name: 'Relevance',
      nameLocation: 'center',
      nameGap: 25,
      nameTextStyle: {
        color: chartColors.textMuted,
        fontSize: 11,
      },
      min: 50,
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
      name: 'Frequency',
      nameLocation: 'center',
      nameGap: 35,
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
        
        return `
          <div style="font-weight: 600; margin-bottom: 8px;">${keyword.word}</div>
          <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
            <div style="width: 8px; height: 8px; border-radius: 2px; background: ${categoryColors[keyword.category]};"></div>
            <span style="color: ${chartColors.textSecondary}; text-transform: capitalize;">${keyword.category}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Frequency</span>
            <span style="font-weight: 600;">${keyword.count}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Relevance</span>
            <span style="font-weight: 600;">${keyword.relevance}%</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Trend</span>
            <span style="font-weight: 600; color: ${trendColor};">${trendIcon} ${keyword.trend}</span>
          </div>
        `
      },
    },
    series: [
      {
        type: 'scatter',
        symbolSize: (data: { value: number[] } | number[]) => {
          // Size based on count (8-40px range)
          const values = Array.isArray(data) ? data : data.value
          const count = values[1] ?? 0
          return Math.max(12, Math.min(40, (count / maxCount) * 40))
        },
        data: props.data.map((k) => ({
          value: [k.relevance, k.count],
          keyword: k,
          itemStyle: {
            color: isSelected(k.id) ? accentColor : categoryColors[k.category] || accentColorRgba,
            opacity: props.selectedKeywords.length === 0 || isSelected(k.id) ? 0.85 : 0.3,
            borderColor: isSelected(k.id) ? accentColor : 'transparent',
            borderWidth: isSelected(k.id) ? 2 : 0,
            shadowBlur: isSelected(k.id) ? 10 : 0,
            shadowColor: isSelected(k.id) ? 'rgba(245, 158, 11, 0.5)' : 'transparent',
          },
        })),
        emphasis: {
          itemStyle: {
            opacity: 1,
            borderColor: accentColor,
            borderWidth: 2,
          },
        },
        label: {
          show: true,
          position: 'top',
          formatter: (params: unknown) => {
            const p = params as { data: { keyword: Keyword } }
            return p.data.keyword.word
          },
          fontSize: 10,
          color: chartColors.textSecondary,
          distance: 5,
        },
      },
    ],
  }
})

function handleChartClick(params: unknown) {
  const p = params as { data?: { keyword: Keyword } }
  if (p.data?.keyword) {
    emit('keywordToggled', p.data.keyword.id)
  }
}

// Stats
const stats = computed(() => {
  const trendingUp = props.data.filter((k) => k.trend === 'up').length
  const painPoints = props.data.filter((k) => k.category === 'pain').length
  return { trendingUp, painPoints }
})
</script>

<template>
  <div class="keyword-bubble-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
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
        <div class="text-right">
          <div class="text-lg font-bold text-amber-400">{{ stats.trendingUp }}</div>
          <div class="text-[10px] text-tertiary">Trending Up</div>
        </div>
      </div>
    </div>
    
    <!-- Category Legend -->
    <div class="flex items-center gap-4 mb-4">
      <div v-for="(color, category) in categoryColors" :key="category" class="flex items-center gap-1.5">
        <div class="w-2.5 h-2.5 rounded-full" :style="{ backgroundColor: color }" />
        <span class="text-[10px] text-tertiary capitalize">{{ category }}</span>
      </div>
    </div>
    
    <!-- Chart -->
    <BaseChart
      :option="chartOption"
      height="280px"
      @click="handleChartClick"
    />
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Keyword Map"
      description="This bubble chart shows keywords plotted by relevance (x-axis) and frequency (y-axis). Bubble size indicates how often the keyword appears. Colors represent categories: features, pain points, general topics, and competitor mentions."
      :how-to-use="[
        'Larger bubbles = more frequent keywords',
        'Right side = higher relevance to your search',
        'Click any bubble to filter results',
        'Colors indicate keyword category'
      ]"
      data-source="Keywords are extracted using NLP analysis of post content and weighted by context relevance."
      @close="showHelp = false"
    />
  </div>
</template>
