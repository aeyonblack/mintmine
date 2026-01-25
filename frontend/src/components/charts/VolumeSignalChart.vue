<script setup lang="ts">
/**
 * VolumeSignalChart - Dual-axis chart showing volume (bars) and signal strength (line)
 * Primary trend visualization for understanding topic momentum and opportunity quality
 */
import { ref, computed, onBeforeUnmount } from 'vue'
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
import type { EChartsOption } from 'echarts'
import { HelpCircle } from 'lucide-vue-next'

const props = defineProps<{
  data: TrendDataPoint[]
  selectedRange?: { start: Date; end: Date } | null
}>()

const emit = defineEmits<{
  (e: 'rangeSelected', range: { start: Date; end: Date } | null): void
}>()

// Help panel state
const showHelp = ref(false)

// Track dragging state to only emit on release, not during drag
const isDragging = ref(false)
const pendingRange = ref<{ start: Date; end: Date } | null>(null)
let dragEndTimeout: NodeJS.Timeout | null = null

// Calculate summary stats
const stats = computed(() => {
  const totalVolume = props.data.reduce((acc, d) => acc + d.count, 0)
  const avgSignal = props.data.length > 0
    ? Math.round(props.data.reduce((acc, d) => acc + d.signalStrength, 0) / props.data.length)
    : 0
  const firstItem = props.data[0]
  const peakDay = firstItem
    ? props.data.reduce((max, d) => d.count > max.count ? d : max, firstItem)
    : null

  return { totalVolume, avgSignal, peakDay }
})

// Calculate dataZoom range from selected date range
const dataZoomRange = computed(() => {
  if (!props.selectedRange || props.data.length === 0) {
    return { start: 0, end: 100 }
  }

  // Find indices of start and end dates
  const startIdx = props.data.findIndex(d => new Date(d.date) >= props.selectedRange!.start)
  const endIdx = props.data.findIndex(d => new Date(d.date) > props.selectedRange!.end)

  if (startIdx === -1) return { start: 0, end: 100 }

  // Convert to percentages
  const start = Math.round((startIdx / props.data.length) * 100)
  const end = endIdx === -1 ? 100 : Math.round((endIdx / props.data.length) * 100)

  return { start: Math.max(0, start), end: Math.min(100, end) }
})

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  const axisOptions = getAxisOptions()
  
  const dates = props.data.map((d) => d.date)
  const counts = props.data.map((d) => d.count)
  const signals = props.data.map((d) => d.signalStrength)
  
  return {
    ...baseOptions,
    grid: {
      left: 48,
      right: 48,
      top: 24,
      bottom: 64,
      containLabel: false,
    },
    legend: {
      show: true,
      bottom: 0,
      left: 'center',
      textStyle: {
        color: chartColors.textSecondary,
        fontSize: 11,
      },
      icon: 'circle',
      itemWidth: 8,
      itemHeight: 8,
      itemGap: 24,
    },
    xAxis: {
      type: 'category',
      data: dates,
      ...axisOptions.xAxis,
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 10,
        formatter: (value: string) => formatChartDate(value),
        interval: Math.floor(dates.length / 6),
      },
      boundaryGap: true,
    },
    yAxis: [
      {
        type: 'value',
        name: 'Volume',
        nameTextStyle: {
          color: chartColors.textMuted,
          fontSize: 10,
          padding: [0, 0, 0, -30],
        },
        position: 'left',
        ...axisOptions.yAxis,
        axisLabel: {
          color: chartColors.textMuted,
          fontSize: 10,
          formatter: (value: number) => value.toString(),
        },
        splitLine: {
          lineStyle: {
            color: chartColors.border,
            opacity: 0.2,
          },
        },
      },
      {
        type: 'value',
        name: 'Signal',
        nameTextStyle: {
          color: chartColors.textMuted,
          fontSize: 10,
          padding: [0, -30, 0, 0],
        },
        position: 'right',
        min: 0,
        max: 100,
        ...axisOptions.yAxis,
        axisLabel: {
          color: chartColors.textMuted,
          fontSize: 10,
          formatter: (value: number) => `${value}`,
        },
        splitLine: {
          show: false,
        },
      },
    ],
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
        const p = params as Array<{ axisValue: string; seriesName: string; value: number; color: string }>
        if (!Array.isArray(p) || !p[0]) return ''
        const date = formatChartDate(p[0].axisValue)
        
        let html = `<div style="font-weight: 500; margin-bottom: 8px;">${date}</div>`
        p.forEach((item) => {
          const unit = item.seriesName === 'Signal Strength' ? '/100' : ''
          html += `
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
              <span style="background: ${item.color}; width: 8px; height: 8px; border-radius: 50%;"></span>
              <span style="color: ${chartColors.textSecondary};">${item.seriesName}</span>
              <span style="font-weight: 600; margin-left: auto;">${item.value}${unit}</span>
            </div>
          `
        })
        return html
      },
    },
    dataZoom: [
      {
        type: 'inside',
        start: dataZoomRange.value.start,
        end: dataZoomRange.value.end,
        zoomLock: false,
      },
      {
        type: 'slider',
        show: true,
        height: 24,
        bottom: 28,
        start: dataZoomRange.value.start,
        end: dataZoomRange.value.end,
        borderColor: 'transparent',
        backgroundColor: 'rgba(30, 41, 59, 0.3)',
        fillerColor: 'rgba(34, 211, 238, 0.15)',
        handleIcon: 'path://M-9.5,0L-9.5,28L-3.5,28L-3.5,0L-9.5,0ZM3.5,0L3.5,28L9.5,28L9.5,0L3.5,0Z',
        handleSize: '100%',
        handleStyle: {
          color: '#22d3ee',
          borderColor: '#22d3ee',
        },
        textStyle: {
          color: chartColors.textMuted,
          fontSize: 10,
        },
        brushSelect: false,
        moveHandleSize: 6,
        dataBackground: {
          lineStyle: {
            color: 'transparent',
          },
          areaStyle: {
            color: 'rgba(34, 211, 238, 0.1)',
          },
        },
        selectedDataBackground: {
          lineStyle: {
            color: '#22d3ee',
            opacity: 0.5,
          },
          areaStyle: {
            color: 'rgba(34, 211, 238, 0.2)',
          },
        },
      },
    ],
    series: [
      {
        name: 'Volume',
        type: 'bar',
        yAxisIndex: 0,
        data: counts,
        barWidth: '60%',
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(139, 92, 246, 0.85)' },  // Vibrant violet
              { offset: 1, color: 'rgba(139, 92, 246, 0.15)' },
            ],
          },
          borderRadius: [4, 4, 0, 0],
          shadowBlur: 8,
          shadowColor: 'rgba(139, 92, 246, 0.3)',
        },
        emphasis: {
          itemStyle: {
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 0,
              y2: 1,
              colorStops: [
                { offset: 0, color: 'rgba(139, 92, 246, 1)' },
                { offset: 1, color: 'rgba(139, 92, 246, 0.25)' },
              ],
            },
            shadowBlur: 15,
            shadowColor: 'rgba(139, 92, 246, 0.5)',
          },
        },
      },
      {
        name: 'Signal Strength',
        type: 'line',
        yAxisIndex: 1,
        data: signals,
        smooth: 0.4,
        symbol: 'circle',
        symbolSize: 8,
        showSymbol: false,
        lineStyle: {
          width: 3,
          color: '#22d3ee',  // Vibrant cyan
          shadowBlur: 8,
          shadowColor: 'rgba(34, 211, 238, 0.4)',
        },
        itemStyle: {
          color: '#22d3ee',
          borderColor: chartColors.background,
          borderWidth: 2,
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            shadowColor: 'rgba(34, 211, 238, 0.6)',
            shadowBlur: 20,
          },
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(34, 211, 238, 0.5)' },
              { offset: 1, color: 'rgba(34, 211, 238, 0.05)' },
            ],
          },
          opacity: 1,
        },
      },
    ],
  }
})

function handleDataZoom(params: unknown) {
  const p = params as { start?: number; end?: number; batch?: Array<{ start?: number; end?: number }> }
  let start: number | undefined
  let end: number | undefined

  if (p.batch) {
    start = p.batch[0]?.start
    end = p.batch[0]?.end
  } else {
    start = p.start
    end = p.end
  }

  if (start !== undefined && end !== undefined && props.data.length > 0) {
    // User is dragging - mark the drag state
    isDragging.value = true

    const startIdx = Math.floor((start / 100) * (props.data.length - 1))
    const endIdx = Math.ceil((end / 100) * (props.data.length - 1))

    // Store the pending range
    if (startIdx === 0 && endIdx === props.data.length - 1) {
      pendingRange.value = null
    } else {
      const startDate = props.data[startIdx]?.date
      const endDate = props.data[endIdx]?.date
      if (startDate && endDate) {
        pendingRange.value = {
          start: new Date(startDate),
          end: new Date(endDate),
        }
      }
    }

    // Clear previous timeout
    if (dragEndTimeout) {
      clearTimeout(dragEndTimeout)
    }

    // Set new timeout to emit only when dragging stops (300ms of no movement)
    dragEndTimeout = setTimeout(() => {
      isDragging.value = false
      // Emit the range selection only after dragging completes
      emit('rangeSelected', pendingRange.value)
      dragEndTimeout = null
    }, 300)
  }
}

// Clean up timeout on component unmount
onBeforeUnmount(() => {
  if (dragEndTimeout) {
    clearTimeout(dragEndTimeout)
  }
})
</script>

<template>
  <div class="volume-signal-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <div class="flex items-center gap-2">
          <h3 class="text-sm font-medium text-primary">
            Volume & Signal Strength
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
          Results count vs. pain signal intensity over time
        </p>
      </div>
      
      <!-- Stats -->
      <div class="flex items-center gap-6">
        <div class="text-right">
          <div class="text-lg font-semibold text-primary">
            {{ stats.totalVolume.toLocaleString() }}
          </div>
          <div class="text-[10px] text-tertiary uppercase tracking-wider">
            Total Results
          </div>
        </div>
        <div class="text-right">
          <div class="text-lg font-semibold text-cyan-400">
            {{ stats.avgSignal }}
            <span class="text-xs text-tertiary font-normal">/100</span>
          </div>
          <div class="text-[10px] text-tertiary uppercase tracking-wider">
            Avg Signal
          </div>
        </div>
      </div>
    </div>
    
    <!-- Chart -->
    <BaseChart
      :option="chartOption"
      height="280px"
      @data-zoom="handleDataZoom"
    />
    
    <!-- Selected range indicator -->
    <Transition
      enter-active-class="transition-all duration-200"
      leave-active-class="transition-all duration-150"
      enter-from-class="opacity-0 -translate-y-1"
      leave-to-class="opacity-0 -translate-y-1"
    >
      <div
        v-if="selectedRange"
        class="mt-4 flex items-center justify-between text-xs"
      >
        <div class="text-secondary">
          Viewing 
          <span class="text-primary font-medium">
            {{ formatChartDate(selectedRange.start.toISOString()) }}
          </span>
          to
          <span class="text-primary font-medium">
            {{ formatChartDate(selectedRange.end.toISOString()) }}
          </span>
        </div>
        <button
          @click="emit('rangeSelected', null)"
          class="text-cyan-400 hover:text-cyan-300 transition-colors"
        >
          Reset zoom
        </button>
      </div>
    </Transition>
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Volume & Signal Strength"
      description="This chart shows two key metrics: the number of matching results (gray bars) and the pain signal strength (green line). High volume with high signal indicates a validated opportunity. High volume with low signal suggests noise. Low volume with high signal points to an underserved niche."
      :how-to-use="[
        'Drag the slider at the bottom to zoom into a specific date range',
        'Use mouse scroll while hovering to zoom in/out',
        'Hover over any point to see exact values for that day',
        'Look for periods where the green line spikes above the bars - these are high-quality opportunities'
      ]"
      data-source="Signal strength is calculated from engagement metrics (upvotes, comments) for discussion platforms, and from star ratings + review depth for app stores. Higher values indicate stronger pain signals from users."
      @close="showHelp = false"
    />
  </div>
</template>
