<script setup lang="ts">
/**
 * RatingTrendChart - Average rating over time
 * Shows weekly rating trends for App Store and/or Google Play
 * Clean, minimal design with smooth lines
 */
import { computed } from 'vue'
import BaseChart from './BaseChart.vue'
import { chartColors, getBaseChartOptions, getAxisOptions } from '@/composables/useChartConfig'
import type { RatingTrendPoint } from '@/composables/useReviewAggregation'
import type { EChartsOption } from 'echarts'

// Import brand SVG assets
import appStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import googlePlayIcon from '@/assets/google-play-svgrepo-com.svg'

const props = defineProps<{
  data: RatingTrendPoint[]
  hasAppStore: boolean
  hasGooglePlay: boolean
}>()

// Calculate summary stats
const stats = computed(() => {
  let appStoreSum = 0
  let appStoreCount = 0
  let googlePlaySum = 0
  let googlePlayCount = 0

  for (const point of props.data) {
    if (point.appStoreAvg !== null) {
      appStoreSum += point.appStoreAvg * point.appStoreCount
      appStoreCount += point.appStoreCount
    }
    if (point.googlePlayAvg !== null) {
      googlePlaySum += point.googlePlayAvg * point.googlePlayCount
      googlePlayCount += point.googlePlayCount
    }
  }

  return {
    appStoreAvg: appStoreCount > 0 ? Math.round((appStoreSum / appStoreCount) * 10) / 10 : 0,
    googlePlayAvg:
      googlePlayCount > 0 ? Math.round((googlePlaySum / googlePlayCount) * 10) / 10 : 0,
    appStoreCount,
    googlePlayCount,
    totalReviews: appStoreCount + googlePlayCount,
  }
})

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  const axisOptions = getAxisOptions()

  const weekLabels = props.data.map((d) => d.weekLabel)
  const appStoreRatings = props.data.map((d) => d.appStoreAvg)
  const googlePlayRatings = props.data.map((d) => d.googlePlayAvg)

  // Only include series that have data
  const series: any[] = []

  if (props.hasAppStore) {
    series.push({
      name: 'App Store',
      type: 'line',
      data: appStoreRatings,
      smooth: 0.4,
      symbol: 'circle',
      symbolSize: 8,
      showSymbol: true,
      connectNulls: true,
      lineStyle: {
        width: 3,
        color: '#3b82f6',
        shadowBlur: 10,
        shadowColor: 'rgba(59, 130, 246, 0.4)',
      },
      itemStyle: {
        color: '#3b82f6',
        borderColor: chartColors.background,
        borderWidth: 2,
      },
      emphasis: {
        focus: 'series',
        scale: 1.2,
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(59, 130, 246, 0.25)' },
            { offset: 1, color: 'rgba(59, 130, 246, 0.02)' },
          ],
        },
      },
    })
  }

  if (props.hasGooglePlay) {
    series.push({
      name: 'Google Play',
      type: 'line',
      data: googlePlayRatings,
      smooth: 0.4,
      symbol: 'circle',
      symbolSize: 8,
      showSymbol: true,
      connectNulls: true,
      lineStyle: {
        width: 3,
        color: '#10b981',
        shadowBlur: 10,
        shadowColor: 'rgba(16, 185, 129, 0.4)',
      },
      itemStyle: {
        color: '#10b981',
        borderColor: chartColors.background,
        borderWidth: 2,
      },
      emphasis: {
        focus: 'series',
        scale: 1.2,
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(16, 185, 129, 0.25)' },
            { offset: 1, color: 'rgba(16, 185, 129, 0.02)' },
          ],
        },
      },
    })
  }

  return {
    ...baseOptions,
    grid: {
      left: 40,
      right: 20,
      top: 16,
      bottom: series.length > 1 ? 36 : 24,
      containLabel: false,
    },
    legend:
      series.length > 1
        ? {
            show: true,
            bottom: 0,
            left: 'center',
            textStyle: {
              color: chartColors.textSecondary,
              fontSize: 10,
            },
            icon: 'circle',
            itemWidth: 6,
            itemHeight: 6,
            itemGap: 16,
          }
        : { show: false },
    xAxis: {
      type: 'category',
      data: weekLabels,
      ...axisOptions.xAxis,
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 9,
        interval: Math.max(0, Math.floor(weekLabels.length / 5) - 1),
      },
      boundaryGap: false,
    },
    yAxis: {
      type: 'value',
      min: 1,
      max: 5,
      interval: 1,
      ...axisOptions.yAxis,
      axisLabel: {
        color: chartColors.textMuted,
        fontSize: 9,
        formatter: (value: number) => `${value}★`,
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
        fontSize: 11,
      },
      formatter: (params: unknown) => {
        const p = params as Array<{
          axisValue: string
          seriesName: string
          value: number
          color: string
          dataIndex: number
        }>
        if (!Array.isArray(p) || !p[0]) return ''

        const dataPoint = props.data[p[0].dataIndex]
        if (!dataPoint) return ''

        let html = `<div style="font-weight: 500; margin-bottom: 6px; font-size: 11px;">Week of ${p[0].axisValue}</div>`
        p.forEach((item) => {
          if (item.value === null) return
          const count =
            item.seriesName === 'App Store' ? dataPoint.appStoreCount : dataPoint.googlePlayCount
          html += `
            <div style="display: flex; align-items: center; gap: 6px; margin-bottom: 3px; font-size: 11px;">
              <span style="background: ${item.color}; width: 6px; height: 6px; border-radius: 50%;"></span>
              <span style="color: ${chartColors.textSecondary};">${item.seriesName}</span>
              <span style="font-weight: 600; margin-left: auto;">${item.value.toFixed(1)}★</span>
              <span style="color: ${chartColors.textMuted}; font-size: 9px;">${count} reviews</span>
            </div>
          `
        })
        return html
      },
    },
    series,
  }
})
</script>

<template>
  <div class="rating-trend-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div>
        <h3 class="text-xs font-semibold text-primary uppercase tracking-wider">Rating Trends</h3>
        <p class="text-[10px] text-tertiary mt-0.5">Weekly average ratings</p>
      </div>

      <!-- Compact Stats -->
      <div class="flex items-center gap-4">
        <div v-if="hasAppStore" class="flex items-center gap-2">
          <div class="w-5 h-5 rounded-md bg-blue-500/10 flex items-center justify-center">
            <img :src="appStoreIcon" alt="App Store" class="w-4 h-4" />
          </div>
          <div>
            <div class="text-sm font-semibold text-blue-400">
              {{ stats.appStoreAvg.toFixed(1) }}★
            </div>
            <div class="text-[9px] text-tertiary">{{ stats.appStoreCount }} reviews</div>
          </div>
        </div>
        <div v-if="hasGooglePlay" class="flex items-center gap-2">
          <div class="w-5 h-5 rounded-md bg-green-500/10 flex items-center justify-center">
            <img :src="googlePlayIcon" alt="Google Play" class="w-4 h-4" />
          </div>
          <div>
            <div class="text-sm font-semibold text-green-400">
              {{ stats.googlePlayAvg.toFixed(1) }}★
            </div>
            <div class="text-[9px] text-tertiary">{{ stats.googlePlayCount }} reviews</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Chart -->
    <BaseChart :option="chartOption" height="180px" />
  </div>
</template>
