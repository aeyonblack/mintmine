import { computed, type Ref } from 'vue'
import type { EChartsOption } from 'echarts'
import type { EngagementChannelItem, EngagementTimeSeriesPoint } from '@/types/engagement'
import {
  chartColors,
  formatChartDate,
  getAxisOptions,
  getBaseChartOptions,
} from '@/composables/useChartConfig'

function mergeOption(base: Partial<EChartsOption>, ext: EChartsOption): EChartsOption {
  return { ...base, ...ext }
}

function withLegendBottom() {
  return {
    legend: {
      bottom: 0,
      left: 'center',
      textStyle: {
        color: chartColors.textSecondary,
        fontSize: 11,
        fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
      },
      icon: 'circle',
      itemWidth: 8,
      itemHeight: 8,
      itemGap: 20,
    },
  }
}

export function useEngagementCharts(
  points: Ref<EngagementTimeSeriesPoint[]>,
  channels: Ref<EngagementChannelItem[]>,
) {
  const dateLabels = computed(() => points.value.map((point) => formatChartDate(point.date)))

  const runsTrendOption = computed<EChartsOption>(() => {
    const base = getBaseChartOptions()
    const axis = getAxisOptions()

    return mergeOption(base, {
      textStyle: {
        fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        color: chartColors.textSecondary,
      },
      ...withLegendBottom(),
      grid: { top: 24, right: 12, left: 12, bottom: 50, containLabel: true },
      xAxis: {
        ...axis.xAxis,
        type: 'category',
        boundaryGap: true,
        data: dateLabels.value,
        axisLabel: {
          color: chartColors.textMuted,
          fontSize: 10,
          fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        },
      },
      yAxis: {
        ...axis.yAxis,
        type: 'value',
        minInterval: 1,
        axisLabel: {
          color: chartColors.textMuted,
          fontSize: 10,
          fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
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
          fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        },
        formatter: (params: unknown) => {
          const items = params as Array<{
            axisValueLabel?: string
            seriesName: string
            value: number
            color: string
          }>
          if (!Array.isArray(items) || items.length === 0) return ''
          const total = items.find((item) => item.seriesName === 'Total')?.value ?? 0
          let html = `<div style="font-weight:600;margin-bottom:8px;">${items[0].axisValueLabel ?? ''}</div>`
          for (const item of items) {
            html += `
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px;">
                <span style="width:8px;height:8px;background:${item.color};display:inline-block;"></span>
                <span style="color:${chartColors.textSecondary};">${item.seriesName}</span>
                <span style="margin-left:auto;font-weight:600;">${item.value}</span>
              </div>
            `
          }
          html += `<div style="margin-top:8px;padding-top:8px;border-top:1px solid ${chartColors.border};display:flex;justify-content:space-between;">
              <span style="color:${chartColors.textSecondary};">Net Total</span>
              <span style="font-weight:600;">${total}</span>
            </div>`
          return html
        },
      },
      series: [
        {
          name: 'Total',
          type: 'line',
          smooth: 0.25,
          showSymbol: true,
          symbol: 'circle',
          symbolSize: 6,
          data: points.value.map((point) => point.runs_total),
          lineStyle: { width: 4, color: chartColors.mint },
          itemStyle: { color: chartColors.mint },
        },
        {
          name: 'Completed',
          type: 'line',
          smooth: 0.25,
          showSymbol: false,
          data: points.value.map((point) => point.runs_completed),
          lineStyle: { width: 3, color: chartColors.blue },
          itemStyle: { color: chartColors.blue },
        },
        {
          name: 'Failed',
          type: 'line',
          smooth: 0.25,
          showSymbol: false,
          data: points.value.map((point) => point.runs_failed),
          lineStyle: { width: 3, color: chartColors.negative, type: 'dashed' },
          itemStyle: { color: chartColors.negative },
        },
      ],
    })
  })

  const deliveryTrendOption = computed<EChartsOption>(() => {
    const base = getBaseChartOptions()
    const axis = getAxisOptions()

    return mergeOption(base, {
      textStyle: {
        fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        color: chartColors.textSecondary,
      },
      ...withLegendBottom(),
      grid: { top: 24, right: 12, left: 12, bottom: 50, containLabel: true },
      xAxis: {
        ...axis.xAxis,
        type: 'category',
        boundaryGap: true,
        data: dateLabels.value,
        axisLabel: {
          color: chartColors.textMuted,
          fontSize: 10,
          fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        },
      },
      yAxis: {
        ...axis.yAxis,
        type: 'value',
        minInterval: 1,
        axisLabel: {
          color: chartColors.textMuted,
          fontSize: 10,
          fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        },
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: chartColors.surface,
        borderColor: chartColors.border,
        borderWidth: 1,
        textStyle: {
          color: chartColors.textPrimary,
          fontSize: 12,
          fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        },
        formatter: (params: unknown) => {
          const items = params as Array<{
            axisValueLabel?: string
            seriesName: string
            value: number
            color: string
          }>
          if (!Array.isArray(items) || items.length === 0) return ''
          const delivered = items.find((item) => item.seriesName === 'Delivered')?.value ?? 0
          const failed = items.find((item) => item.seriesName === 'Failed')?.value ?? 0
          const total = delivered + failed
          const rate = total > 0 ? Math.round((delivered / total) * 100) : 0

          let html = `<div style="font-weight:600;margin-bottom:8px;">${items[0].axisValueLabel ?? ''}</div>`
          for (const item of items) {
            html += `
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px;">
                <span style="width:8px;height:8px;background:${item.color};display:inline-block;"></span>
                <span style="color:${chartColors.textSecondary};">${item.seriesName}</span>
                <span style="margin-left:auto;font-weight:600;">${item.value}</span>
              </div>
            `
          }

          html += `<div style="margin-top:8px;padding-top:8px;border-top:1px solid ${chartColors.border};display:flex;justify-content:space-between;">
              <span style="color:${chartColors.textSecondary};">Success Rate</span>
              <span style="font-weight:600;">${rate}%</span>
            </div>`
          return html
        },
      },
      series: [
        {
          name: 'Delivered',
          type: 'bar',
          stack: 'delivery',
          barMaxWidth: 28,
          data: points.value.map((point) => point.notifications_sent),
          itemStyle: { color: '#A78BFA', borderRadius: 0 },
        },
        {
          name: 'Failed',
          type: 'bar',
          stack: 'delivery',
          barMaxWidth: 28,
          data: points.value.map((point) => point.notifications_failed),
          itemStyle: { color: '#6D28D9', borderRadius: 0 },
        },
      ],
    })
  })

  const channelPerformanceOption = computed<EChartsOption>(() => {
    const base = getBaseChartOptions()
    const axis = getAxisOptions()
    const sortedChannels = [...channels.value].sort(
      (a, b) =>
        b.notifications_sent + b.notifications_failed - (a.notifications_sent + a.notifications_failed),
    )

    return mergeOption(base, {
      textStyle: {
        fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        color: chartColors.textSecondary,
      },
      ...withLegendBottom(),
      grid: { top: 16, right: 12, left: 116, bottom: 46, containLabel: true },
      xAxis: {
        ...axis.xAxis,
        type: 'value',
        axisLabel: {
          color: chartColors.textMuted,
          fontSize: 10,
          fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        },
      },
      yAxis: {
        ...axis.yAxis,
        type: 'category',
        inverse: true,
        data: sortedChannels.map((channel) => channel.channel),
        axisLabel: {
          color: chartColors.textSecondary,
          fontSize: 11,
          fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
          formatter: (value: string) => value[0]?.toUpperCase() + value.slice(1),
        },
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: chartColors.surface,
        borderColor: chartColors.border,
        borderWidth: 1,
        textStyle: {
          color: chartColors.textPrimary,
          fontSize: 12,
          fontFamily: 'JetBrains Mono, Fira Code, ui-monospace, monospace',
        },
        formatter: (params: unknown) => {
          const items = params as Array<{
            name: string
            seriesName: string
            value: number
            color: string
          }>
          if (!Array.isArray(items) || items.length === 0) return ''
          const delivered = items.find((item) => item.seriesName === 'Delivered')?.value ?? 0
          const failed = items.find((item) => item.seriesName === 'Failed')?.value ?? 0
          const total = delivered + failed
          const deliveredPct = total > 0 ? Math.round((delivered / total) * 100) : 0

          let html = `<div style="font-weight:600;margin-bottom:8px;">${items[0].name}</div>`
          for (const item of items) {
            html += `
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px;">
                <span style="width:8px;height:8px;background:${item.color};display:inline-block;"></span>
                <span style="color:${chartColors.textSecondary};">${item.seriesName}</span>
                <span style="margin-left:auto;font-weight:600;">${item.value}</span>
              </div>
            `
          }
          html += `<div style="margin-top:8px;padding-top:8px;border-top:1px solid ${chartColors.border};display:flex;justify-content:space-between;">
              <span style="color:${chartColors.textSecondary};">Delivered Share</span>
              <span style="font-weight:600;">${deliveredPct}%</span>
            </div>`
          return html
        },
      },
      series: [
        {
          name: 'Delivered',
          type: 'bar',
          stack: 'channel',
          barMaxWidth: 24,
          data: sortedChannels.map((channel) => channel.notifications_sent),
          itemStyle: { color: '#A3E635', borderRadius: 0 },
        },
        {
          name: 'Failed',
          type: 'bar',
          stack: 'channel',
          barMaxWidth: 24,
          data: sortedChannels.map((channel) => channel.notifications_failed),
          itemStyle: { color: '#65A30D', borderRadius: 0 },
        },
      ],
    })
  })

  return {
    runsTrendOption,
    deliveryTrendOption,
    channelPerformanceOption,
  }
}
