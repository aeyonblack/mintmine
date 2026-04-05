<script setup lang="ts">
/**
 * CommunityDistributionChart
 *
 * Reddit-only distribution view for the user-selected subreddits.
 * Mirrors existing canvas chart conventions and toggles subreddit filters.
 */
import { ref, computed } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
} from '@/composables/useChartConfig'
import type { CommunityDistribution } from '@/mocks/sourcesMocks'
import type { EChartsOption } from 'echarts'
import { HelpCircle } from 'lucide-vue-next'

const props = defineProps<{
  data: CommunityDistribution[]
  activeSubreddits: string[]
  disabled?: boolean
  disableReason?: 'not-in-search' | 'filtered-out' | null
}>()

const emit = defineEmits<{
  (e: 'subredditToggled', subreddit: string): void
}>()

const showHelp = ref(false)

const sortedCommunities = computed(() => {
  return [...props.data].sort((a, b) => b.count - a.count)
})

const totals = computed(() => {
  const total = props.data.reduce((sum, item) => sum + item.count, 0)
  return { total }
})

const chartHeight = computed(() => {
  const rowCount = Math.max(sortedCommunities.value.length, 1)
  return `${Math.max(180, rowCount * 38 + 28)}px`
})

function isSelected(subreddit: string): boolean {
  return props.activeSubreddits.includes(subreddit)
}

function getAxisLabelState(subreddit: string) {
  if (props.disabled) return 'disabled'
  if (isSelected(subreddit)) return 'selected'
  if (props.activeSubreddits.length > 0) return 'muted'
  return 'default'
}

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  const maxCount = Math.max(
    ...sortedCommunities.value.map((item) => item.count),
    1,
  )

  return {
    ...baseOptions,
    animation: true,
    animationDuration: 800,
    animationEasing: 'elasticOut',
    animationDelay: (idx: number) => idx * 45,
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
      data: sortedCommunities.value.map((item) => item.name),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        show: true,
        width: 106,
        overflow: 'truncate',
        fontSize: 11,
        formatter: (value: string) => {
          const state = getAxisLabelState(value)
          return `{${state}|r/${value}}`
        },
        rich: {
          default: {
            color: chartColors.textPrimary,
            fontSize: 11,
            fontWeight: 500,
          },
          selected: {
            color: '#C084FC',
            fontSize: 11,
            fontWeight: 700,
          },
          muted: {
            color: chartColors.textMuted,
            fontSize: 11,
            fontWeight: 500,
          },
          disabled: {
            color: chartColors.textMuted,
            fontSize: 11,
            fontWeight: 500,
            opacity: 0.5,
          },
        },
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
        const entries = params as Array<{ name: string }>
        const entry = entries?.[0]
        if (!entry) return ''

        const community = sortedCommunities.value.find((item) => item.name === entry.name)
        if (!community) return ''

        return `
          <div style="font-weight: 600; margin-bottom: 8px;">r/${community.name}</div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Results</span>
            <span style="font-weight: 600;">${community.count.toLocaleString()}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Share</span>
            <span style="font-weight: 600;">${community.percentage}%</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Avg engagement</span>
            <span style="font-weight: 600;">${community.avgEngagement.toLocaleString()}</span>
          </div>
        `
      },
    },
    series: [
      {
        type: 'bar',
        data: sortedCommunities.value.map((item) => {
          const isZero = item.count === 0
          const displayValue = isZero ? maxCount * 0.05 : item.count

          return {
            value: displayValue,
            itemStyle: {
              color: props.disabled
                ? 'rgba(192, 132, 252, 0.14)'
                : isZero
                  ? 'rgba(192, 132, 252, 0.14)'
                  : isSelected(item.id)
                  ? 'rgba(192, 132, 252, 1)'
                  : props.activeSubreddits.length === 0
                    ? 'rgba(192, 132, 252, 0.84)'
                    : 'rgba(192, 132, 252, 0.28)',
              borderRadius: 0,
              borderColor:
                !props.disabled && !isZero && isSelected(item.id) ? '#C084FC' : 'transparent',
              borderWidth: !props.disabled && !isZero && isSelected(item.id) ? 2 : 0,
              shadowBlur:
                !props.disabled && !isZero && isSelected(item.id)
                  ? 14
                  : !props.disabled && !isZero && props.activeSubreddits.length === 0
                    ? 7
                    : 0,
              shadowColor:
                !props.disabled && !isZero && isSelected(item.id)
                  ? 'rgba(192, 132, 252, 0.45)'
                  : !props.disabled && !isZero && props.activeSubreddits.length === 0
                    ? 'rgba(192, 132, 252, 0.22)'
                    : 'transparent',
            },
            emphasis: {
              itemStyle: isZero || props.disabled
                ? {
                    color: 'rgba(192, 132, 252, 0.14)',
                    borderColor: 'transparent',
                    borderWidth: 0,
                    shadowBlur: 0,
                    shadowColor: 'transparent',
                  }
                : {
                    color: '#C084FC',
                    shadowBlur: 16,
                    shadowColor: 'rgba(192, 132, 252, 0.52)',
                  },
            },
          }
        }),
        barWidth: 22,
        label: {
          show: true,
          position: 'right',
          color: chartColors.textSecondary,
          fontSize: 11,
          formatter: (params: { dataIndex: number }) => {
            const community = sortedCommunities.value[params.dataIndex]
            if (!community) return ''
            if (props.disabled && community.count === 0) return '0'
            return community.count.toLocaleString()
          },
        },
      },
    ],
  }
})

function handleChartClick(params: unknown) {
  if (props.disabled) return

  const payload = params as { name?: string }
  if (!payload.name) return

  const community = props.data.find((item) => item.name === payload.name)
  if (community) {
    emit('subredditToggled', community.id)
  }
}
</script>

<template>
  <div
    class="community-distribution-chart transition-opacity"
    :class="{ 'opacity-40 pointer-events-none': disabled }"
  >
    <div class="flex items-center justify-between mb-5">
      <div>
        <div class="flex items-center gap-2">
          <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
            Community Distribution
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
          Click to filter by subreddit
        </p>
      </div>

      <div class="text-right">
        <div class="text-2xl font-bold text-primary">
          {{ totals.total.toLocaleString() }}
        </div>
        <div class="text-[10px] text-tertiary uppercase tracking-wider">
          Reddit Results
        </div>
      </div>
    </div>

    <div
      v-if="disabled"
      class="mb-3 px-2 py-1 bg-strata-800/50 border border-strata-700 rounded text-[10px] text-tertiary text-center"
    >
      <template v-if="disableReason === 'not-in-search'">
        Reddit not included in search
      </template>
      <template v-else>
        Select Reddit in Source Distribution to enable
      </template>
    </div>

    <BaseChart
      :option="chartOption"
      :height="chartHeight"
      @click="handleChartClick"
    />

    <ChartHelpPanel
      :open="showHelp"
      title="Community Distribution"
      description="This view shows how the final visible Reddit results are distributed across the subreddits you selected for the search."
      :how-to-use="[
        'Click a bar to focus Reddit results from that subreddit',
        'Counts update with the current canvas filters and visible result set',
        'Zero-count communities stay visible so coverage gaps are obvious'
      ]"
      data-source="Counts are computed from the current result list after search, ranking, and active canvas filters."
      @close="showHelp = false"
    />
  </div>
</template>
