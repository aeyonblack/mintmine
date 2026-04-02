<script setup lang="ts">
/**
 * PainPointTreemap - Interactive treemap showing pain point clusters
 * Elegant hierarchical visualization with severity-based coloring
 */
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import type { ECharts } from 'echarts'
import ChartHelpPanel from './ChartHelpPanel.vue'
import type { PainPoint } from '@/mocks/keywordsMocks'
import { HelpCircle, AlertTriangle } from 'lucide-vue-next'
import { chartColors, getBaseChartOptions } from '@/composables/useChartConfig'

const props = defineProps<{
  data: PainPoint[]
  selectedPainPoints: string[]
}>()

const emit = defineEmits<{
  (e: 'painPointToggled', painPointId: string): void
}>()

interface PainPointTreemapTooltipParams {
  data: {
    name: string
    severity: 'high' | 'medium' | 'low'
    value: number
  }
}

interface PainPointTreemapClickParams {
  componentType?: string
  data?: {
    id?: string
  }
}

const chartRef = ref<HTMLElement>()
let chartInstance: ECharts | null = null
let resizeObserver: ResizeObserver | null = null
const showHelp = ref(false)

// Severity color mapping
const severityColors = {
  high: '#f43f5e',
  medium: '#f59e0b',
  low: '#64748b',
}

// Stats
const stats = computed(() => {
  const highSeverity = props.data.filter((p) => p.severity === 'high').length
  const total = props.data.reduce((acc, p) => acc + p.count, 0)
  return { highSeverity, total }
})

// Prepare treemap data
const treemapData = computed(() => {
  const hasSelection = props.selectedPainPoints.length > 0

  return props.data.map((painPoint) => {
    const isSelected = props.selectedPainPoints.includes(painPoint.id)
    const baseColor = severityColors[painPoint.severity]

    return {
      name: painPoint.theme,
      value: painPoint.count,
      id: painPoint.id,
      severity: painPoint.severity,
      sentiment: painPoint.sentiment,
      itemStyle: {
        color: isSelected ? baseColor : hasSelection ? `${baseColor}40` : `${baseColor}BB`,
        borderColor: isSelected ? chartColors.textPrimary : chartColors.surface,
        borderWidth: isSelected ? 2 : 1,
        shadowBlur: isSelected ? 12 : 0,
        shadowColor: isSelected ? `${baseColor}80` : 'transparent',
      },
      emphasis: {
        itemStyle: {
          color: baseColor,
          shadowBlur: 16,
          shadowColor: `${baseColor}AA`,
        },
      },
    }
  })
})

// Chart options
const chartOptions = computed(() => {
  return {
    ...getBaseChartOptions(),
    tooltip: {
      trigger: 'item',
      backgroundColor: chartColors.surface,
      borderColor: chartColors.border,
      borderWidth: 1,
      textStyle: { color: chartColors.textPrimary, fontSize: 12 },
      formatter: (params: PainPointTreemapTooltipParams) => {
        const data = params.data
        const severityLabels = { high: 'Critical', medium: 'Important', low: 'Minor' }
        const severityLabel = severityLabels[data.severity as keyof typeof severityLabels]

        return `
          <div style="padding: 4px;">
            <div style="font-weight: 600; margin-bottom: 4px;">${data.name}</div>
            <div style="color: ${severityColors[data.severity as keyof typeof severityColors]}; font-size: 11px; font-weight: 600;">
              ${severityLabel} · ${data.value} mentions
            </div>
          </div>
        `
      },
    },
    series: [
      {
        type: 'treemap',
        data: treemapData.value,
        width: '100%',
        height: '100%',
        roam: false,
        nodeClick: 'link',
        breadcrumb: { show: false },
        label: {
          show: true,
          position: 'inside',
          formatter: '{b}',
          fontSize: 11,
          fontWeight: 500,
          color: chartColors.textPrimary,
          textShadowColor: 'rgba(0,0,0,0.5)',
          textShadowBlur: 4,
        },
        upperLabel: { show: false },
        levels: [
          {
            itemStyle: {
              borderColor: chartColors.surface,
              borderWidth: 2,
              gapWidth: 3,
            },
          },
        ],
      },
    ],
  }
})

// Initialize chart
onMounted(async () => {
  await nextTick()
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value)
  chartInstance.setOption(chartOptions.value)

  // Handle click
  chartInstance.on('click', (params: PainPointTreemapClickParams) => {
    if (params.componentType === 'series' && params.data.id) {
      emit('painPointToggled', params.data.id)
    }
  })

  // Resize observer
  resizeObserver = new ResizeObserver(() => {
    chartInstance?.resize()
  })
  resizeObserver.observe(chartRef.value)
})

onBeforeUnmount(() => {
  resizeObserver?.disconnect()
  chartInstance?.dispose()
})

// Update chart when data or selection changes
watch([chartOptions], () => {
  chartInstance?.setOption(chartOptions.value)
}, { deep: true })
</script>

<template>
  <div class="pain-point-treemap bg-strata-800/30 rounded-2xl p-5">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-2">
        <h3 class="text-xs font-semibold text-primary uppercase tracking-wide">
          Pain Points
        </h3>
        <button
          @click="showHelp = true"
          class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-700 transition-all"
          aria-label="Learn more"
        >
          <HelpCircle :size="12" />
        </button>
      </div>

      <div class="flex items-center gap-1.5 text-rose-400">
        <AlertTriangle :size="14" />
        <span class="text-lg font-bold">{{ stats.highSeverity }}</span>
        <span class="text-[10px] text-tertiary">critical</span>
      </div>
    </div>

    <!-- Legend -->
    <div class="flex items-center justify-center gap-4 mb-4 text-[10px]">
      <div class="flex items-center gap-1.5">
        <div class="w-2.5 h-2.5 rounded-sm bg-rose-500"></div>
        <span class="text-tertiary">Critical</span>
      </div>
      <div class="flex items-center gap-1.5">
        <div class="w-2.5 h-2.5 rounded-sm bg-amber-500"></div>
        <span class="text-tertiary">Important</span>
      </div>
      <div class="flex items-center gap-1.5">
        <div class="w-2.5 h-2.5 rounded-sm bg-slate-500"></div>
        <span class="text-tertiary">Minor</span>
      </div>
    </div>

    <!-- Chart -->
    <div ref="chartRef" class="w-full h-48" />

    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Pain Points"
      description="Treemap showing pain points sized by frequency. Colors indicate severity."
      :how-to-use="[
        'Click any block to filter results',
        'Block size = mention frequency',
        'Red = Critical, Amber = Important, Gray = Minor',
      ]"
      data-source="Pain points extracted using sentiment analysis."
      @close="showHelp = false"
    />
  </div>
</template>
