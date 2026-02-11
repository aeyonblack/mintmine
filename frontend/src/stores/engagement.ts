import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  getEngagementChannels,
  getEngagementOverview,
  getEngagementTimeseries,
} from '@/services/engagement'
import type {
  EngagementChannelsResponse,
  EngagementOverview,
  EngagementRange,
  EngagementTimeSeriesResponse,
} from '@/types/engagement'

const DEFAULT_RANGE: EngagementRange = '7d'

export const useEngagementStore = defineStore('engagement', () => {
  const selectedRange = ref<EngagementRange>(DEFAULT_RANGE)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const overview = ref<EngagementOverview | null>(null)
  const timeseries = ref<EngagementTimeSeriesResponse | null>(null)
  const channels = ref<EngagementChannelsResponse | null>(null)

  async function refresh(range: EngagementRange = selectedRange.value) {
    selectedRange.value = range
    loading.value = true
    error.value = null

    try {
      const [overviewData, timeseriesData, channelsData] = await Promise.all([
        getEngagementOverview({ range }),
        getEngagementTimeseries({ range }),
        getEngagementChannels({ range }),
      ])
      overview.value = overviewData
      timeseries.value = timeseriesData
      channels.value = channelsData
    } catch (err: unknown) {
      error.value = err instanceof Error ? err.message : 'Failed to load engagement analytics'
    } finally {
      loading.value = false
    }
  }

  return {
    selectedRange,
    loading,
    error,
    overview,
    timeseries,
    channels,
    refresh,
  }
})
