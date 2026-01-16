<script setup lang="ts">
/**
 * StoreRatingChart - Compact horizontal bar chart for app store ratings
 * Flat bars with no rounded corners, minimal styling
 */
import { ref, computed } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
} from '@/composables/useChartConfig'
import type { EChartsOption } from 'echarts'
import { HelpCircle, Star } from 'lucide-vue-next'

// Import SVG assets
import appStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import googlePlayIcon from '@/assets/google-play-svgrepo-com.svg'

export interface RatingData {
  rating: number
  count: number
  percentage: number
}

const props = defineProps<{
  data: RatingData[]
  store: 'appstore' | 'googleplay'
  selectedRatings: number[]
  disabled?: boolean
  disableReason?: 'not-in-search' | 'filtered-out' | null  // Why the chart is disabled
}>()

const emit = defineEmits<{
  (e: 'ratingToggled', rating: number): void
}>()

// Help panel state
const showHelp = ref(false)

// Store info
const storeInfo = computed(() => {
  if (props.store === 'appstore') {
    return {
      name: 'App Store',
      icon: appStoreIcon,
    }
  }
  return {
    name: 'Google Play',
    icon: googlePlayIcon,
  }
})

// Check if rating is selected
function isSelected(rating: number): boolean {
  return props.selectedRatings.includes(rating)
}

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
  const maxCount = Math.max(...props.data.map((d) => d.count))
  
  return {
    ...baseOptions,
    animation: true,
    animationDuration: 800,
    animationEasing: 'elasticOut',
    animationDelay: (idx: number) => idx * 60,
    grid: {
      left: 40,
      right: 50,
      top: 4,
      bottom: 4,
      containLabel: false,
    },
    xAxis: {
      type: 'value',
      show: false,
      max: maxCount * 1.2,
    },
    yAxis: {
      type: 'category',
      data: props.data.map((d) => `${d.rating}`),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: chartColors.textSecondary,
        fontSize: 11,
        fontWeight: 500,
        formatter: (value: string) => `${value}★`,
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
        const firstItem = p[0]
        const rating = props.data.find((d) => d.rating === parseInt(firstItem.name))
        if (!rating) return ''
        
        return `
          <div style="font-weight: 600; margin-bottom: 8px;">${rating.rating} Star Reviews</div>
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
        data: props.data.map((d) => ({
          value: d.count,
          itemStyle: {
            // Vibrant purple with glow, dimmed when disabled
            color: props.disabled
              ? 'rgba(192, 132, 252, 0.25)'
              : isSelected(d.rating)
                ? 'rgba(192, 132, 252, 1)'
                : props.selectedRatings.length === 0
                  ? 'rgba(192, 132, 252, 0.85)'
                  : 'rgba(192, 132, 252, 0.3)',
            borderRadius: 0, // No rounded corners - flat
            borderColor: !props.disabled && isSelected(d.rating) ? '#C084FC' : 'transparent',
            borderWidth: !props.disabled && isSelected(d.rating) ? 2 : 0,
            shadowBlur: !props.disabled && isSelected(d.rating) ? 20 : !props.disabled && props.selectedRatings.length === 0 ? 12 : 0,
            shadowColor: !props.disabled && isSelected(d.rating) ? 'rgba(192, 132, 252, 0.6)' : 'rgba(192, 132, 252, 0.3)',
          },
        })),
        barWidth: 16,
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
            color: '#C084FC',
            shadowBlur: 25,
            shadowColor: 'rgba(192, 132, 252, 0.7)',
          },
        },
      },
    ],
  }
})

function handleChartClick(params: unknown) {
  // Ignore clicks when disabled
  if (props.disabled) return
  
  const p = params as { name?: string }
  if (p.name) {
    const rating = parseInt(p.name)
    if (!isNaN(rating)) {
      emit('ratingToggled', rating)
    }
  }
}
</script>

<template>
  <div 
    class="store-rating-chart transition-opacity"
    :class="{ 'opacity-40 pointer-events-none': disabled }"
  >
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-2.5">
        <img
          :src="storeInfo.icon"
          :alt="storeInfo.name"
          class="w-5 h-5"
          :class="{ 'grayscale': disabled }"
        />
        <h3 class="text-xs font-semibold uppercase tracking-wide"
            :class="disabled ? 'text-tertiary' : 'text-primary'">
          {{ storeInfo.name }}
        </h3>
        <button
          @click="showHelp = true"
          class="w-4 h-4 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
          aria-label="Learn more about this chart"
        >
          <HelpCircle :size="12" />
        </button>
      </div>
      
      <!-- Average rating -->
      <div class="flex items-center gap-1.5">
        <Star :size="14" class="text-yellow-400 fill-yellow-400" :class="{ 'opacity-40': disabled }" />
        <span class="text-base font-bold" :class="disabled ? 'text-tertiary' : 'text-primary'">{{ avgRating }}</span>
      </div>
    </div>
    
    <!-- Disabled indicator -->
    <div v-if="disabled" class="mb-2 px-2 py-1 bg-strata-800/50 border border-strata-700 rounded text-[10px] text-tertiary text-center">
      <template v-if="disableReason === 'not-in-search'">
        {{ storeInfo.name }} not included in search
      </template>
      <template v-else>
        Select {{ storeInfo.name }} in Source Distribution to enable
      </template>
    </div>
    
    <!-- Chart -->
    <BaseChart
      :option="chartOption"
      height="140px"
      @click="handleChartClick"
    />
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      :title="`${storeInfo.name} Ratings`"
      :description="`Distribution of reviews by star rating from ${storeInfo.name}. Low ratings (1-2 stars) often contain detailed pain points. High ratings (4-5 stars) reveal what users love.`"
      :how-to-use="[
        'Click a rating bar to filter to that star count',
        'Selected ratings glow to indicate active filter',
        'Focus on 1-2 star reviews for pain point discovery',
        'Compare with the other store for platform-specific issues'
      ]"
      :data-source="`Reviews are collected from ${storeInfo.name} that match your search query.`"
      @close="showHelp = false"
    />
  </div>
</template>
