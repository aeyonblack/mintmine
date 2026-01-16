<script setup lang="ts">
/**
 * RatingDistribution - Bar chart showing app store rating breakdown
 * Uses blue gradient for visual variety
 */
import { ref, computed } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
  getAxisOptions,
} from '@/composables/useChartConfig'
import type { RatingDistribution } from '@/mocks/sourcesMocks'
import type { EChartsOption } from 'echarts'
import { HelpCircle, Star } from 'lucide-vue-next'

const props = defineProps<{
  data: RatingDistribution[]
  selectedRatings: number[]
}>()

const emit = defineEmits<{
  (e: 'ratingToggled', rating: number): void
}>()

// Help panel state
const showHelp = ref(false)

// Rating colors (yellow gradient for stars)
const ratingColors = [
  '#ef4444', // 1 star - red
  '#f97316', // 2 stars - orange
  '#eab308', // 3 stars - yellow
  '#84cc16', // 4 stars - lime
  '#22c55e', // 5 stars - green
]

// Calculate average rating
const avgRating = computed(() => {
  let totalCount = 0
  let weightedSum = 0
  
  props.data.forEach((r) => {
    totalCount += r.count
    weightedSum += r.rating * r.count
  })
  
  return totalCount > 0 ? (weightedSum / totalCount).toFixed(1) : '0.0'
})

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  const axisOptions = getAxisOptions()
  
  return {
    ...baseOptions,
    grid: {
      left: 48,
      right: 8,
      top: 8,
      bottom: 24,
      containLabel: false,
    },
    xAxis: {
      type: 'value',
      ...axisOptions.xAxis,
      axisLabel: {
        show: false,
      },
      splitLine: {
        show: false,
      },
    },
    yAxis: {
      type: 'category',
      data: props.data.map((d) => `${d.rating}★`),
      ...axisOptions.yAxis,
      axisLabel: {
        color: chartColors.textSecondary,
        fontSize: 12,
        fontWeight: 500,
      },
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
        const ratingStr = p[0].name.replace('★', '')
        const rating = props.data.find((d) => d.rating === parseInt(ratingStr))
        if (!rating) return ''
        
        return `
          <div style="font-weight: 500; margin-bottom: 8px;">${rating.rating} Star Reviews</div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Count</span>
            <span style="font-weight: 600;">${rating.count.toLocaleString()}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Share</span>
            <span style="font-weight: 600;">${rating.percentage}%</span>
          </div>
        `
      },
    },
    series: [
      {
        type: 'bar',
        data: props.data.map((d, i) => ({
          value: d.count,
          itemStyle: {
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 1,
              y2: 0,
              colorStops: [
                { offset: 0, color: ratingColors[i] ?? chartColors.blue },
                { offset: 1, color: `${ratingColors[i] ?? chartColors.blue}66` },
              ],
            },
            borderRadius: [0, 4, 4, 0],
            opacity: props.selectedRatings.length === 0 || props.selectedRatings.includes(d.rating) ? 1 : 0.3,
          },
        })),
        barWidth: 20,
        label: {
          show: true,
          position: 'right',
          color: chartColors.textMuted,
          fontSize: 10,
          formatter: (params: { dataIndex: number }) => {
            const rating = props.data[params.dataIndex]
            return rating ? `${rating.percentage}%` : ''
          },
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.3)',
          },
        },
      },
    ],
  }
})

function handleChartClick(params: unknown) {
  const p = params as { name?: string }
  if (p.name) {
    const ratingStr = p.name.replace('★', '')
    const rating = parseInt(ratingStr)
    if (!isNaN(rating)) {
      emit('ratingToggled', rating)
    }
  }
}
</script>

<template>
  <div class="rating-distribution">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div>
        <div class="flex items-center gap-2">
          <h3 class="text-sm font-medium text-primary">
            App Store Ratings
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
          Review distribution by star rating
        </p>
      </div>
      
      <!-- Average rating -->
      <div class="flex items-center gap-2">
        <Star :size="18" class="text-yellow-400 fill-yellow-400" />
        <div>
          <div class="text-lg font-semibold text-primary">
            {{ avgRating }}
          </div>
          <div class="text-[10px] text-tertiary uppercase tracking-wider">
            Avg Rating
          </div>
        </div>
      </div>
    </div>
    
    <!-- Chart -->
    <BaseChart
      :option="chartOption"
      height="160px"
      @click="handleChartClick"
    />
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="App Store Ratings"
      description="This chart shows the distribution of reviews by star rating from app stores (iOS App Store and Google Play). Low ratings (1-2 stars) often contain the most detailed pain points and feature requests. High ratings (4-5 stars) reveal what users love."
      :how-to-use="[
        'Click a rating bar to filter to reviews with that star count',
        'Focus on 1-2 star reviews to find pain points',
        'Compare 5-star to 1-star to understand the gap',
        'Multiple ratings can be selected'
      ]"
      data-source="Ratings are collected from iOS App Store and Google Play Store reviews that match your search query."
      @close="showHelp = false"
    />
  </div>
</template>
