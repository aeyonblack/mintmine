<script setup lang="ts">
/**
 * PersonaSentimentChart - Radial sentiment visualization by persona
 * Beautiful circular layout showing how different personas feel
 */
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import type { ECharts } from 'echarts'
import ChartHelpPanel from './ChartHelpPanel.vue'
import type { PersonaSentiment } from '@/mocks/audienceMocks'
import { HelpCircle, ThumbsUp, Meh, ThumbsDown } from 'lucide-vue-next'
import { chartColors, getBaseChartOptions } from '@/composables/useChartConfig'

const props = defineProps<{
  data: PersonaSentiment[]
  selectedPersonas: string[]
}>()

const emit = defineEmits<{
  (e: 'personaToggled', personaId: string): void
}>()

interface PersonaSentimentTooltipParams {
  data: {
    name: string
  }
}

interface PersonaSentimentClickParams {
  componentType?: string
  name?: string
}

const chartRef = ref<HTMLElement>()
let chartInstance: ECharts | null = null
let resizeObserver: ResizeObserver | null = null
const showHelp = ref(false)

// Vibrant sentiment colors
const sentimentColors = {
  positive: '#10b981',  // Emerald
  neutral: '#8b5cf6',   // Violet
  negative: '#f43f5e',  // Rose
}

// Check if persona is selected
function isSelected(personaId: string): boolean {
  return props.selectedPersonas.includes(personaId)
}

// Calculate overall sentiment stats
const sentimentStats = computed(() => {
  let totalPositive = 0
  let totalNeutral = 0
  let totalNegative = 0

  props.data.forEach(p => {
    totalPositive += p.positive
    totalNeutral += p.neutral
    totalNegative += p.negative
  })

  const count = props.data.length
  return {
    positive: Math.round(totalPositive / count),
    neutral: Math.round(totalNeutral / count),
    negative: Math.round(totalNegative / count),
  }
})

// Chart options
const chartOptions = computed(() => {
  const hasSelection = props.selectedPersonas.length > 0

  return {
    ...getBaseChartOptions(),
    tooltip: {
      trigger: 'item',
      backgroundColor: chartColors.surface,
      borderColor: chartColors.border,
      borderWidth: 1,
      textStyle: { color: chartColors.textPrimary, fontSize: 12 },
      formatter: (params: PersonaSentimentTooltipParams) => {
        const data = params.data
        const persona = props.data.find(p => p.personaName === data.name)
        if (!persona) return ''

        return `
          <div style="padding: 4px;">
            <div style="font-weight: 600; margin-bottom: 8px;">${persona.personaName}</div>
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
              <div style="width: 8px; height: 8px; border-radius: 2px; background: ${sentimentColors.positive};"></div>
              <span style="color: ${chartColors.textMuted};">Positive</span>
              <span style="font-weight: 600; margin-left: auto;">${persona.positive}%</span>
            </div>
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
              <div style="width: 8px; height: 8px; border-radius: 2px; background: ${sentimentColors.neutral};"></div>
              <span style="color: ${chartColors.textMuted};">Neutral</span>
              <span style="font-weight: 600; margin-left: auto;">${persona.neutral}%</span>
            </div>
            <div style="display: flex; align-items: center; gap: 8px;">
              <div style="width: 8px; height: 8px; border-radius: 2px; background: ${sentimentColors.negative};"></div>
              <span style="color: ${chartColors.textMuted};">Negative</span>
              <span style="font-weight: 600; margin-left: auto;">${persona.negative}%</span>
            </div>
          </div>
        `
      },
    },
    polar: {
      radius: ['15%', '75%'],
    },
    angleAxis: {
      type: 'category',
      data: props.data.map(p => p.personaName),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 11,
        fontWeight: 500,
      },
      splitLine: {
        show: true,
        lineStyle: { color: chartColors.border, opacity: 0.3 },
      },
    },
    radiusAxis: {
      type: 'value',
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { show: false },
      splitLine: {
        lineStyle: { color: chartColors.border, opacity: 0.2, type: 'dashed' },
      },
      max: 100,
    },
    series: [
      {
        name: 'Positive',
        type: 'bar',
        data: props.data.map(p => ({
          value: p.positive,
          name: p.personaName,
          itemStyle: {
            color: isSelected(p.personaId) || !hasSelection
              ? sentimentColors.positive
              : `${sentimentColors.positive}40`,
            shadowBlur: isSelected(p.personaId) ? 15 : !hasSelection ? 8 : 0,
            shadowColor: `${sentimentColors.positive}80`,
          },
        })),
        coordinateSystem: 'polar',
        roundCap: true,
        barGap: '-100%',
        z: 3,
      },
      {
        name: 'Neutral',
        type: 'bar',
        data: props.data.map(p => ({
          value: p.neutral,
          name: p.personaName,
          itemStyle: {
            color: isSelected(p.personaId) || !hasSelection
              ? sentimentColors.neutral
              : `${sentimentColors.neutral}40`,
            shadowBlur: isSelected(p.personaId) ? 15 : !hasSelection ? 8 : 0,
            shadowColor: `${sentimentColors.neutral}80`,
          },
        })),
        coordinateSystem: 'polar',
        roundCap: true,
        barGap: '-100%',
        z: 2,
      },
      {
        name: 'Negative',
        type: 'bar',
        data: props.data.map(p => ({
          value: p.negative,
          name: p.personaName,
          itemStyle: {
            color: isSelected(p.personaId) || !hasSelection
              ? sentimentColors.negative
              : `${sentimentColors.negative}40`,
            shadowBlur: isSelected(p.personaId) ? 15 : !hasSelection ? 8 : 0,
            shadowColor: `${sentimentColors.negative}80`,
          },
        })),
        coordinateSystem: 'polar',
        roundCap: true,
        barGap: '-100%',
        z: 1,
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
  chartInstance.on('click', (params: PersonaSentimentClickParams) => {
    if (params.componentType === 'series') {
      const personaName = params.name
      const persona = props.data.find(p => p.personaName === personaName)
      if (persona) {
        emit('personaToggled', persona.personaId)
      }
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
  <div class="persona-sentiment-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div class="flex items-center gap-2">
        <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
          Sentiment Distribution
        </h3>
        <button
          @click="showHelp = true"
          class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
          aria-label="Learn more"
        >
          <HelpCircle :size="14" />
        </button>
      </div>

      <!-- Overall sentiment stats -->
      <div class="flex items-center gap-4">
        <div class="flex items-center gap-1.5">
          <ThumbsUp :size="14" class="text-emerald-400" />
          <span class="text-sm font-bold text-emerald-400">{{ sentimentStats.positive }}%</span>
        </div>
        <div class="flex items-center gap-1.5">
          <Meh :size="14" class="text-violet-400" />
          <span class="text-sm font-bold text-violet-400">{{ sentimentStats.neutral }}%</span>
        </div>
        <div class="flex items-center gap-1.5">
          <ThumbsDown :size="14" class="text-rose-400" />
          <span class="text-sm font-bold text-rose-400">{{ sentimentStats.negative }}%</span>
        </div>
      </div>
    </div>

    <!-- Radial Chart -->
    <div ref="chartRef" class="w-full h-80" />

    <!-- Legend -->
    <div class="flex items-center justify-center gap-6 mt-6">
      <div class="flex items-center gap-2.5">
        <div
          class="w-3.5 h-3.5 rounded"
          :style="{
            backgroundColor: sentimentColors.positive,
            boxShadow: '0 0 12px rgba(16, 185, 129, 0.5)'
          }"
        />
        <span class="text-sm font-medium text-emerald-400">Positive</span>
      </div>
      <div class="flex items-center gap-2.5">
        <div
          class="w-3.5 h-3.5 rounded"
          :style="{
            backgroundColor: sentimentColors.neutral,
            boxShadow: '0 0 12px rgba(139, 92, 246, 0.5)'
          }"
        />
        <span class="text-sm font-medium text-violet-400">Neutral</span>
      </div>
      <div class="flex items-center gap-2.5">
        <div
          class="w-3.5 h-3.5 rounded"
          :style="{
            backgroundColor: sentimentColors.negative,
            boxShadow: '0 0 12px rgba(244, 63, 94, 0.5)'
          }"
        />
        <span class="text-sm font-medium text-rose-400">Negative</span>
      </div>
    </div>

    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Sentiment Distribution"
      description="Radial visualization showing sentiment breakdown across user personas. Each spoke represents a persona, with layered bars showing positive, neutral, and negative sentiment."
      :how-to-use="[
        'Click any persona spoke to filter results',
        'Outer ring = Positive sentiment',
        'Middle ring = Neutral sentiment',
        'Inner ring = Negative sentiment',
        'Compare sentiment patterns across personas'
      ]"
      data-source="Sentiment analyzed using NLP on post content, combined with persona identification."
      @close="showHelp = false"
    />
  </div>
</template>
