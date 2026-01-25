<script setup lang="ts">
/**
 * SourceDistributionChart - Bold horizontal bar chart with brand icons
 * Flat bars, no rounded corners, minimal aesthetic
 */
import { ref, computed } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
} from '@/composables/useChartConfig'
import type { SourceDistribution } from '@/mocks/sourcesMocks'
import type { EChartsOption } from 'echarts'
import { HelpCircle } from 'lucide-vue-next'

// Import SVG assets
import redditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import appStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import googlePlayIcon from '@/assets/google-play-svgrepo-com.svg'

// Source icons mapping
const sourceIconMap: Record<string, string> = {
  reddit: redditIcon,
  appstore: appStoreIcon,
  googleplay: googlePlayIcon,
}

// Simple inline SVGs for sources without asset files
const inlineIcons: Record<string, string> = {
  hackernews: `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"/></svg>`,
  producthunt: `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M13.604 8.4h-3.405V12h3.405c.996 0 1.801-.806 1.801-1.801 0-.993-.805-1.799-1.801-1.799zM12 0C5.372 0 0 5.372 0 12s5.372 12 12 12 12-5.372 12-12S18.628 0 12 0zm1.604 14.4h-3.405V18H7.801V6h5.804c2.319 0 4.2 1.88 4.2 4.199 0 2.321-1.881 4.201-4.201 4.201z"/></svg>`,
}

const props = defineProps<{
  data: SourceDistribution[]
  selectedSources: string[]
  disabledSources?: string[]  // Sources not included in search - completely disabled
}>()

const emit = defineEmits<{
  (e: 'sourceToggled', sourceId: string): void
}>()

// Help panel state
const showHelp = ref(false)

// Calculate totals
const totals = computed(() => {
  const total = props.data.reduce((acc, s) => acc + s.count, 0)
  return { total }
})

// Check if source is selected in canvas filter
function isSelected(sourceId: string): boolean {
  return props.selectedSources.includes(sourceId)
}

// Check if source is disabled (not in search)
function isDisabled(sourceId: string): boolean {
  return props.disabledSources?.includes(sourceId) ?? false
}

// Get icon for source
function getSourceIcon(sourceId: string): { type: 'svg' | 'inline'; src: string } {
  if (sourceIconMap[sourceId]) {
    return { type: 'svg', src: sourceIconMap[sourceId] }
  }
  if (inlineIcons[sourceId]) {
    return { type: 'inline', src: inlineIcons[sourceId] }
  }
  return { type: 'inline', src: '' }
}

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()

  // Sort by count descending, but keep all sources visible (even 0-count)
  const sortedData = [...props.data].sort((a, b) => b.count - a.count)
  // Find max count from non-zero entries, or use 1 if all are 0
  const nonZeroCount = sortedData.filter(d => d.count > 0)
  const maxCount = nonZeroCount.length > 0 ? Math.max(...nonZeroCount.map((d) => d.count)) : 1
  
  return {
    ...baseOptions,
    animation: true,
    animationDuration: 800,
    animationEasing: 'elasticOut',
    animationDelay: (idx: number) => idx * 50,
    grid: {
      left: 130,
      right: 70,
      top: 8,
      bottom: 8,
      containLabel: false,
    },
    xAxis: {
      type: 'value',
      show: false,
      max: maxCount * 1.12,
    },
    yAxis: {
      type: 'category',
      data: sortedData.map((d) => d.name),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { show: false },
      inverse: true,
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
        const p = params as Array<{ name: string; value: number }>
        if (!Array.isArray(p) || !p[0]) return ''
        const firstItem = p[0]
        const source = sortedData.find((s) => s.name === firstItem.name)
        if (!source) return ''
        
        return `
          <div style="font-weight: 600; margin-bottom: 8px;">${source.name}</div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Results</span>
            <span style="font-weight: 600;">${source.count.toLocaleString()}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Share</span>
            <span style="font-weight: 600;">${source.percentage}%</span>
          </div>
        `
      },
    },
    series: [
      {
        type: 'bar',
        data: sortedData.map((d) => {
          // Show minimum bar width for 0-count sources so they remain visible (but dimmed)
          const displayValue = d.count === 0 ? maxCount * 0.05 : d.count

          return {
            value: displayValue,
            itemStyle: {
              // Disabled sources get transparent bars, selected get full purple, others get dimmed purple
              color: isDisabled(d.id)
                ? 'rgba(192, 132, 252, 0.1)'
                : isSelected(d.id)
                  ? 'rgba(192, 132, 252, 1)'
                  : props.selectedSources.length === 0
                    ? 'rgba(192, 132, 252, 0.85)'
                    : 'rgba(192, 132, 252, 0.3)',
              borderRadius: 0, // No rounded corners - flat
              borderColor: !isDisabled(d.id) && isSelected(d.id) ? '#C084FC' : 'transparent',
              borderWidth: !isDisabled(d.id) && isSelected(d.id) ? 2 : 0,
              shadowBlur: !isDisabled(d.id) && isSelected(d.id) ? 12 : !isDisabled(d.id) && props.selectedSources.length === 0 ? 6 : 0,
              shadowColor: !isDisabled(d.id) && isSelected(d.id) ? 'rgba(192, 132, 252, 0.4)' : 'rgba(192, 132, 252, 0.2)',
            },
          }
        }),
        barWidth: 24,
        label: {
          show: true,
          position: 'right',
          color: chartColors.textSecondary,
          fontSize: 12,
          fontWeight: 500,
          formatter: (params: { dataIndex: number }) => {
            const source = sortedData[params.dataIndex]
            if (!source) return ''
            // Show "Not in search" for disabled sources
            if (isDisabled(source.id)) return 'Not in search'
            // For sources with no results, show a dimmed "0"
            if (source.count === 0) return '0'
            return source.count.toLocaleString()
          },
        },
        emphasis: {
          itemStyle: {
            color: '#C084FC',
            shadowBlur: 15,
            shadowColor: 'rgba(192, 132, 252, 0.5)',
          },
        },
      },
    ],
  }
})

function handleChartClick(params: unknown) {
  const p = params as { name?: string }
  if (p.name) {
    const source = props.data.find((s) => s.name === p.name)
    // Don't allow clicking disabled sources
    if (source && !isDisabled(source.id)) {
      emit('sourceToggled', source.id)
    }
  }
}

// Sort data for icon display
const sortedSources = computed(() => {
  return [...props.data].sort((a, b) => b.count - a.count)
})
</script>

<template>
  <div class="source-distribution-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <div class="flex items-center gap-2">
          <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
            Source Distribution
          </h3>
          <button
            @click="showHelp = true"
            class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
            aria-label="Learn more about this chart"
          >
            <HelpCircle :size="14" />
          </button>
        </div>
        <p class="text-xs text-tertiary mt-1">
          Click to filter by platform
        </p>
      </div>
      
      <!-- Total stat -->
      <div class="text-right">
        <div class="text-2xl font-bold text-primary">
          {{ totals.total.toLocaleString() }}
        </div>
        <div class="text-[10px] text-tertiary uppercase tracking-wider">
          Total Results
        </div>
      </div>
    </div>
    
    <!-- Chart with icons overlay -->
    <div class="relative">
      <!-- Source icons column -->
      <div class="absolute left-0 top-2 bottom-2 w-[120px] flex flex-col justify-around">
        <div
          v-for="source in sortedSources"
          :key="source.id"
          class="flex items-center gap-3 h-[24px] transition-all"
          :class="[
            isDisabled(source.id) 
              ? 'opacity-30 cursor-not-allowed' 
              : isSelected(source.id) ? 'opacity-100 cursor-pointer hover:opacity-80' : selectedSources.length > 0 ? 'opacity-50 cursor-pointer hover:opacity-80' : 'opacity-100 cursor-pointer hover:opacity-80'
          ]"
          @click="!isDisabled(source.id) && emit('sourceToggled', source.id)"
        >
          <!-- Brand icon -->
          <template v-if="getSourceIcon(source.id).type === 'svg'">
            <img
              :src="getSourceIcon(source.id).src"
              :alt="source.name"
              class="w-5 h-5 flex-shrink-0 transition-all"
              :class="{ 
                'grayscale': isDisabled(source.id) || (selectedSources.length > 0 && !isSelected(source.id)) 
              }"
            />
          </template>
          <template v-else>
            <div
              class="w-5 h-5 flex-shrink-0 transition-all"
              :class="[
                source.id === 'hackernews' ? 'text-orange-500' : 'text-orange-600',
                { 'grayscale': isDisabled(source.id) || (selectedSources.length > 0 && !isSelected(source.id)) }
              ]"
              v-html="getSourceIcon(source.id).src"
            />
          </template>
          <!-- Source name -->
          <span
            class="text-xs font-medium truncate transition-all"
            :class="[
              isDisabled(source.id)
                ? 'text-tertiary line-through'
                : isSelected(source.id)
                  ? 'text-purple-400 drop-shadow-[0_0_8px_rgba(192,132,252,0.5)]'
                  : 'text-secondary'
            ]"
          >
            {{ source.name }}
          </span>
        </div>
      </div>
      
      <!-- Chart -->
      <BaseChart
        :option="chartOption"
        :height="`${Math.max(140, props.data.length * 32)}px`"
        @click="handleChartClick"
      />
    </div>
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Source Distribution"
      description="This chart shows how your search results are distributed across different platforms. Each bar represents a data source with the platform's icon for easy identification."
      :how-to-use="[
        'Click any bar or icon to filter results to that source',
        'Selected sources glow purple to indicate active filter',
        'Click again to deselect and show all sources',
        'Hover to see detailed metrics'
      ]"
      data-source="Results are fetched from each platform's API. The count represents posts, reviews, or comments matching your query."
      @close="showHelp = false"
    />
  </div>
</template>
