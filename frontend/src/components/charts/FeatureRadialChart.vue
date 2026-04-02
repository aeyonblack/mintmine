<script setup lang="ts">
/**
 * FeatureRadialChart - Interactive polar chart showing feature categories
 * Clean, bold radial visualization with amber accents
 */
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import type { ECharts } from 'echarts'
import ChartHelpPanel from './ChartHelpPanel.vue'
import type { FeatureRequest } from '@/mocks/keywordsMocks'
import { HelpCircle } from 'lucide-vue-next'
import { chartColors, getBaseChartOptions } from '@/composables/useChartConfig'

const props = defineProps<{
  data: FeatureRequest[]
  selectedFeatures: string[]
}>()

const emit = defineEmits<{
  (e: 'featureToggled', featureId: string): void
}>()

interface FeatureCategoryDatum {
  name: string
  value: number
  growth: number
  featureIds: string[]
}

interface FeatureRadialTooltipParams {
  data: FeatureCategoryDatum
}

interface FeatureRadialClickParams {
  componentType?: string
  name?: string
}

const chartRef = ref<HTMLElement>()
let chartInstance: ECharts | null = null
let resizeObserver: ResizeObserver | null = null
const showHelp = ref(false)

// Group features by category and calculate totals
const categoryData = computed(() => {
  const categories = new Map<string, { count: number; growth: number; features: FeatureRequest[] }>()

  props.data.forEach(feature => {
    const category = feature.category || 'Other'
    if (!categories.has(category)) {
      categories.set(category, { count: 0, growth: 0, features: [] })
    }
    const cat = categories.get(category)!
    cat.count += feature.count
    cat.growth += feature.growth
    cat.features.push(feature)
  })

  return Array.from(categories.entries()).map(([name, data]) => ({
    name,
    value: data.count,
    growth: Math.round(data.growth / data.features.length),
    featureIds: data.features.map(f => f.id),
  })).sort((a, b) => b.value - a.value)
})

// Check if category is selected (any of its features selected)
function isCategorySelected(featureIds: string[]): boolean {
  return featureIds.some(id => props.selectedFeatures.includes(id))
}

// Total requests
const totalRequests = computed(() => {
  return props.data.reduce((acc, f) => acc + f.count, 0)
})

// Chart options
const chartOptions = computed(() => {
  const hasSelection = props.selectedFeatures.length > 0

  return {
    ...getBaseChartOptions(),
    tooltip: {
      trigger: 'item',
      backgroundColor: chartColors.surface,
      borderColor: chartColors.border,
      borderWidth: 1,
      textStyle: {
        color: chartColors.textPrimary,
        fontSize: 12,
      },
      formatter: (params: FeatureRadialTooltipParams) => {
        const data = params.data
        return `
          <div style="padding: 4px;">
            <div style="font-weight: 600; margin-bottom: 4px;">${data.name}</div>
            <div style="color: #f59e0b; font-size: 14px; font-weight: 700;">${data.value} requests</div>
            <div style="color: ${data.growth > 0 ? '#10b981' : '#64748b'}; font-size: 11px; margin-top: 2px;">
              ${data.growth > 0 ? '+' : ''}${data.growth}% growth
            </div>
          </div>
        `
      },
    },
    polar: {
      radius: ['25%', '75%'],
    },
    angleAxis: {
      type: 'category',
      data: categoryData.value.map(d => d.name),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 10,
        fontWeight: 500,
        formatter: (value: string) => value.length > 10 ? value.slice(0, 10) + '...' : value,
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
    },
    series: [
      {
        type: 'bar',
        data: categoryData.value.map((d) => {
          const selected = isCategorySelected(d.featureIds)
          return {
            ...d,
            itemStyle: {
              color: selected ? '#f59e0b' : hasSelection ? 'rgba(245, 158, 11, 0.3)' : 'rgba(245, 158, 11, 0.7)',
              borderColor: selected ? '#fbbf24' : 'transparent',
              borderWidth: selected ? 2 : 0,
              shadowBlur: selected ? 20 : 0,
              shadowColor: selected ? 'rgba(245, 158, 11, 0.5)' : 'transparent',
            },
            emphasis: {
              itemStyle: {
                color: '#fbbf24',
                shadowBlur: 30,
                shadowColor: 'rgba(245, 158, 11, 0.7)',
              },
            },
          }
        }),
        coordinateSystem: 'polar',
        roundCap: true,
        barWidth: '60%',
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
  chartInstance.on('click', (params: FeatureRadialClickParams) => {
    if (params.componentType === 'series') {
      const categoryName = params.name
      const category = categoryData.value.find(c => c.name === categoryName)
      if (category) {
        category.featureIds.forEach(id => emit('featureToggled', id))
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
  <div class="feature-radial-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div class="flex items-center gap-2">
        <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
          Feature Categories
        </h3>
        <button
          @click="showHelp = true"
          class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
          aria-label="Learn more"
        >
          <HelpCircle :size="14" />
        </button>
      </div>

      <div class="text-right">
        <span class="text-xl font-bold text-amber-400">{{ totalRequests }}</span>
        <span class="text-xs text-tertiary ml-1">requests</span>
      </div>
    </div>

    <!-- Chart -->
    <div ref="chartRef" class="w-full h-72" />

    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Feature Categories"
      description="Radial chart showing feature requests by category. Bar height indicates demand volume."
      :how-to-use="[
        'Click any category to filter results',
        'Bar height shows total requests',
        'Categories sorted by demand',
      ]"
      data-source="Features are categorized using semantic clustering."
      @close="showHelp = false"
    />
  </div>
</template>
