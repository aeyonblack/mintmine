<script setup lang="ts">
/**
 * BaseChart - Reusable ECharts wrapper component
 * Provides consistent initialization and resize handling
 */
import { ref, watch, onMounted, onBeforeUnmount, shallowRef } from 'vue'
import * as echarts from 'echarts/core'
import { LineChart, BarChart, ScatterChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  GridComponent,
  LegendComponent,
  DataZoomComponent,
  BrushComponent,
  ToolboxComponent,
  GraphicComponent,
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import type { EChartsOption } from 'echarts'
import { chartColors } from '@/composables/useChartConfig'

// Register ECharts components
echarts.use([
  LineChart,
  BarChart,
  ScatterChart,
  TitleComponent,
  TooltipComponent,
  GridComponent,
  LegendComponent,
  DataZoomComponent,
  BrushComponent,
  ToolboxComponent,
  GraphicComponent,
  CanvasRenderer,
])

const props = defineProps<{
  option: EChartsOption
  height?: string
  loading?: boolean
}>()

const emit = defineEmits<{
  (e: 'brushSelected', params: { start: Date; end: Date }): void
  (e: 'click', params: unknown): void
  (e: 'legendSelectChanged', params: { name: string; selected: Record<string, boolean> }): void
  (e: 'dataZoom', params: unknown): void
}>()

const chartRef = ref<HTMLDivElement>()
const chart = shallowRef<ReturnType<typeof echarts.init>>()

// Initialize chart
onMounted(() => {
  if (!chartRef.value) return
  
  const chartInstance = echarts.init(chartRef.value, undefined, {
    renderer: 'canvas',
  })
  chart.value = chartInstance
  
  chartInstance.setOption(props.option)
  
  // Event handlers
  chartInstance.on('brushSelected', (params: unknown) => {
    const brushParams = params as { batch?: Array<{ areas?: Array<{ coordRange?: [number, number] }> }> }
    if (brushParams.batch?.[0]?.areas?.[0]?.coordRange) {
      const [startIdx, endIdx] = brushParams.batch[0].areas[0].coordRange
      emit('brushSelected', {
        start: new Date(startIdx),
        end: new Date(endIdx),
      })
    }
  })
  
  chartInstance.on('click', (params) => {
    emit('click', params)
  })
  
  chartInstance.on('legendselectchanged', (params: unknown) => {
    const legendParams = params as { name: string; selected: Record<string, boolean> }
    emit('legendSelectChanged', {
      name: legendParams.name,
      selected: legendParams.selected,
    })
  })

  chartInstance.on('dataZoom', (params: unknown) => {
    emit('dataZoom', params)
  })

  // Add resize observer
  const observer = new ResizeObserver(() => {
    chart.value?.resize()
  })
  observer.observe(chartRef.value)
})

// Update chart when options change
// Use merge mode (notMerge: false) to preserve chart state like dataZoom position
// This prevents flickering during interactive operations like range selection
watch(
  () => props.option,
  (newOption) => {
    if (chart.value) {
      const hasGraphic = Object.prototype.hasOwnProperty.call(newOption, 'graphic')
      chart.value.setOption(newOption, {
        // When we render overlay graphics (empty state messaging), we need a full reset
        // so stale graphics don't persist after selection changes.
        notMerge: hasGraphic ? true : false,
        lazyUpdate: false // Apply immediately for responsive feel
      })
    }
  },
  { deep: false }  // Changed from deep: true to avoid unnecessary deep comparisons
)

// Handle loading state
watch(
  () => props.loading,
  (loading) => {
    if (chart.value) {
      if (loading) {
        chart.value.showLoading({
          text: '',
          color: chartColors.textPrimary,
          maskColor: 'rgba(37, 36, 34, 0.78)',
          spinnerRadius: 16,
          lineWidth: 2,
        })
      } else {
        chart.value.hideLoading()
      }
    }
  }
)

// Cleanup
onBeforeUnmount(() => {
  chart.value?.dispose()
})

// Expose chart instance for parent component access
defineExpose({
  getChart: () => chart.value,
})
</script>

<template>
  <div
    ref="chartRef"
    class="w-full"
    :style="{ height: height ?? '200px' }"
  />
</template>
