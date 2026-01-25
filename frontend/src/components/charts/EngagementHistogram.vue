<script setup lang="ts">
/**
 * EngagementHistogram - Bold bar chart showing engagement distribution
 * Flat bars with no rounded corners, smiley icon
 */
import { ref, computed } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
} from '@/composables/useChartConfig'
import type { EngagementBucket } from '@/mocks/sourcesMocks'
import type { EChartsOption } from 'echarts'
import { HelpCircle } from 'lucide-vue-next'

const props = defineProps<{
  data: EngagementBucket[]
  selectedRange?: { min: number; max: number } | null
}>()

const emit = defineEmits<{
  (e: 'rangeSelected', range: { min: number; max: number } | null): void
}>()

// Help panel state
const showHelp = ref(false)

// Check if bucket is selected
function isSelected(bucket: EngagementBucket): boolean {
  if (!props.selectedRange) return false
  return bucket.minValue === props.selectedRange.min && bucket.maxValue === props.selectedRange.max
}

// Calculate stats (only from non-empty buckets for accurate percentages)
const stats = computed(() => {
  const nonEmptyBuckets = props.data.filter((b) => b.count > 0)
  const total = nonEmptyBuckets.reduce((acc, b) => acc + b.count, 0)
  const highEngagement = nonEmptyBuckets
    .filter((b) => b.minValue >= 100)
    .reduce((acc, b) => acc + b.count, 0)
  const highEngagementPercent = total > 0 ? Math.round((highEngagement / total) * 100) : 0

  return { total, highEngagement, highEngagementPercent }
})

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  
  return {
    ...baseOptions,
    animation: true,
    animationDuration: 800,
    animationEasing: 'elasticOut',
    animationDelay: (idx: number) => idx * 80,
    grid: {
      left: 12,
      right: 12,
      top: 24,
      bottom: 36,
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      data: props.data.map((d) => d.range),  // Show all ranges, even if 0 count
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 11,
        fontWeight: 500,
      },
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 10,
      },
      splitLine: {
        lineStyle: {
          color: chartColors.border,
          opacity: 0.15,
        },
      },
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
        const p = params as Array<{ axisValue: string; value: number }>
        if (!Array.isArray(p) || !p[0]) return ''
        const axisValue = p[0].axisValue
        const bucket = props.data.find((d) => d.range === axisValue)
        if (!bucket) return ''
        
        const percentage = stats.value.total > 0 
          ? Math.round((bucket.count / stats.value.total) * 100)
          : 0
        
        return `
          <div style="font-weight: 600; margin-bottom: 8px;">${bucket.range} engagement</div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Results</span>
            <span style="font-weight: 600;">${bucket.count.toLocaleString()}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Share</span>
            <span style="font-weight: 600;">${percentage}%</span>
          </div>
        `
      },
    },
    series: [
      {
        type: 'bar',
        data: props.data.map((d) => {
          // Calculate max non-zero count for proportional bar heights
          const maxCount = Math.max(...props.data.filter(b => b.count > 0).map(b => b.count), 1)
          // Show minimum bar height (5% of max) for empty buckets so they remain visible
          const displayValue = d.count === 0 ? maxCount * 0.05 : d.count

          return {
            value: displayValue,
            itemStyle: {
              // Vibrant purple with glow for selected, dimmed for empty or unselected
              color: isSelected(d)
                ? 'rgba(192, 132, 252, 1)'
                : d.count === 0
                  ? 'rgba(192, 132, 252, 0.15)' // Very dim for empty buckets
                  : !props.selectedRange
                    ? 'rgba(192, 132, 252, 0.85)'
                    : 'rgba(192, 132, 252, 0.3)',
              borderRadius: 0, // No rounded corners - flat
              borderColor: isSelected(d) ? '#C084FC' : 'transparent',
              borderWidth: isSelected(d) ? 2 : 0,
              shadowBlur: isSelected(d) ? 20 : !props.selectedRange && d.count > 0 ? 12 : 0,
              shadowColor: isSelected(d) ? 'rgba(192, 132, 252, 0.6)' : 'rgba(192, 132, 252, 0.3)',
            },
          }
        }),
        barWidth: '55%',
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
  const p = params as { name?: string }
  if (p.name) {
    const bucket = props.data.find((d) => d.range === p.name)
    if (bucket) {
      // Toggle selection
      if (isSelected(bucket)) {
        emit('rangeSelected', null)
      } else {
        emit('rangeSelected', { min: bucket.minValue, max: bucket.maxValue })
      }
    }
  }
}
</script>

<template>
  <div class="engagement-histogram">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-2.5">
        <div>
          <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
            Engagement Distribution
          </h3>
          <p class="text-xs text-tertiary">
            Results grouped by engagement level
          </p>
        </div>
        <button
          @click="showHelp = true"
          class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
          aria-label="Learn more about this chart"
        >
          <HelpCircle :size="14" />
        </button>
      </div>
      
      <!-- High engagement stat -->
      <div class="text-right">
        <div class="text-xl font-bold text-purple-400">
          {{ stats.highEngagementPercent }}%
        </div>
        <div class="text-[10px] text-tertiary uppercase tracking-wider">
          High Engagement (100+)
        </div>
      </div>
    </div>
    
    <!-- Chart -->
    <BaseChart
      :option="chartOption"
      height="180px"
      @click="handleChartClick"
    />
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Engagement Distribution"
      description="This histogram shows how results are distributed across different engagement levels. Engagement is calculated from upvotes, comments, and helpful votes. Higher engagement often indicates more validated pain points."
      :how-to-use="[
        'Click a bar to filter results to that engagement range',
        'Selected bar glows purple to indicate active filter',
        'Focus on high-engagement results (100+) for validated problems',
        'Low-engagement results may reveal emerging issues'
      ]"
      data-source="Engagement = upvotes + (comments × 2) for Reddit/HN, helpful votes for app stores."
      @close="showHelp = false"
    />
  </div>
</template>
