<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { RefreshCw } from 'lucide-vue-next'
import AppLayout from '@/layouts/AppLayout.vue'
import FeatureAccessNotice from '@/components/billing/FeatureAccessNotice.vue'
import CanvasTabs from '@/components/ui/CanvasTabs.vue'
import BaseChart from '@/components/charts/BaseChart.vue'
import { useAuthStore } from '@/stores/auth'
import { useEngagementStore } from '@/stores/engagement'
import { useEngagementCharts } from '@/composables/useEngagementCharts'
import type { EngagementRange } from '@/types/engagement'
import { trackEngagementEvent } from '@/services/engagement'

const authStore = useAuthStore()
const engagementStore = useEngagementStore()
const isBillingGated = computed(() => authStore.billingGateRequired)

type EngagementTab = 'volume' | 'delivery' | 'channel'

interface EngagementTabConfig {
  id: EngagementTab
  label: string
  title: string
  subtitle: string
}

const activeTab = ref<EngagementTab>('volume')
const ranges: EngagementRange[] = ['7d', '14d', '30d', '60d']
const rangeLabel: Record<EngagementRange, string> = {
  '7d': '7D',
  '14d': '14D',
  '30d': '30D',
  '60d': '60D',
}

const tabConfigs: EngagementTabConfig[] = [
  {
    id: 'volume',
    label: 'Volume',
    title: 'Run Volume',
    subtitle: 'Total runs, completed runs, and failed runs over time.',
  },
  {
    id: 'delivery',
    label: 'Delivery',
    title: 'Delivery Health',
    subtitle: 'Sent and failed notifications across the selected period.',
  },
  {
    id: 'channel',
    label: 'Channel',
    title: 'Channel Delivery Split',
    subtitle: 'Notification delivery distribution by channel.',
  },
]

const tabs = tabConfigs.map(({ id, label }) => ({ id, label }))

const selectedRange = computed({
  get: () => engagementStore.selectedRange,
  set: (value: EngagementRange) => {
    if (value === engagementStore.selectedRange) return
    if (isBillingGated.value) return
    void engagementStore.refresh(value)
  },
})

const points = computed(() => engagementStore.timeseries?.points ?? [])
const channelData = computed(() => engagementStore.channels?.channels ?? [])
const overview = computed(() => engagementStore.overview)

const { runsTrendOption, deliveryTrendOption, channelPerformanceOption } = useEngagementCharts(
  points,
  channelData,
)

const activeTabConfig = computed(
  () => tabConfigs.find((tab) => tab.id === activeTab.value) ?? tabConfigs[0],
)

const activeChartOption = computed(() => {
  if (activeTab.value === 'delivery') return deliveryTrendOption.value
  if (activeTab.value === 'channel') return channelPerformanceOption.value
  return runsTrendOption.value
})

const runSuccessRate = computed(() => overview.value?.run_success_rate ?? 0)
const deliverySuccessRate = computed(() => overview.value?.delivery_success_rate ?? 0)
const uniqueResultsViewed = computed(() => overview.value?.unique_results_viewed ?? 0)
const totalUiEvents = computed(() => points.value.reduce((sum, point) => sum + point.ui_events, 0))
const engagedChannels = computed(
  () =>
    channelData.value.filter(
      (channel) => channel.notifications_sent + channel.notifications_failed > 0,
    ).length,
)

const chartHeight = computed(() => {
  if (activeTab.value !== 'channel') return '340px'
  return `${Math.max(260, channelData.value.length * 44)}px`
})

// Force chart remount on tab switch to avoid ECharts series/axis state carry-over.
const chartRenderKey = computed(
  () =>
    `${activeTab.value}:${selectedRange.value}:${points.value.length}:${channelData.value.length}`,
)

watch(activeTab, (tab) => {
  trackEngagementEvent({
    event_name: 'ui.engagement_tab_opened',
    source: 'web',
    platform: 'web',
    entity_type: 'engagement_tab',
    entity_id: tab,
  })
})

watch(
  () => engagementStore.selectedRange,
  (range) => {
    trackEngagementEvent({
      event_name: 'ui.engagement_range_changed',
      source: 'web',
      platform: 'web',
      entity_type: 'engagement_range',
      entity_id: range,
    })
  },
)

onMounted(() => {
  if (!isBillingGated.value) {
    void engagementStore.refresh()
  }
})

watch(
  () => isBillingGated.value,
  (billingGateRequired) => {
    if (!billingGateRequired && !engagementStore.overview && !engagementStore.loading) {
      void engagementStore.refresh()
    }
  },
)
</script>

<template>
  <AppLayout>
    <template #breadcrumbs>
      <span class="text-primary font-medium text-sm">Engagement</span>
    </template>

    <template #page-header></template>

    <div class="space-y-5">
      <FeatureAccessNotice
        v-if="isBillingGated"
        eyebrow="Engagement access"
        title="See what your alert system is producing."
        description="This page tracks run volume, delivery health, and channel performance. Activate a plan to load live engagement analytics."
        intent="engagement"
        :highlights="[
          'Monitor run volume, delivery health, and channel performance in one view.',
          'Track how many unique results people actually open after alerts fire.',
          'Billing reactivates the full reporting period immediately.',
        ]"
      />

      <template v-else>
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div class="inline-flex w-fit bg-strata-900/70 rounded-xl p-1 border border-strata-800">
          <button
            v-for="range in ranges"
            :key="range"
            @click="selectedRange = range"
            class="px-3 py-2 rounded-lg text-sm font-medium transition-colors"
            :class="
              selectedRange === range
                ? 'bg-strata-800 text-primary'
                : 'text-tertiary hover:text-primary'
            "
          >
            {{ rangeLabel[range] }}
          </button>
        </div>

        <button
          @click="engagementStore.refresh(selectedRange)"
          class="inline-flex items-center gap-2 px-3 py-2 rounded-xl border border-strata-800 bg-strata-900/70 text-sm text-secondary hover:text-primary hover:border-strata-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          :disabled="engagementStore.loading"
        >
          <RefreshCw :size="14" :class="{ 'animate-spin': engagementStore.loading }" />
          <span>Refresh</span>
        </button>
      </div>

      <section class="engagement-mono">
        <div class="grid grid-cols-2 xl:grid-cols-4 gap-x-8 gap-y-4 xl:gap-y-0">
          <article class="metric-item">
            <p class="metric-label">
              <span class="metric-dot bg-[#84CC16]"></span>
              Runs
            </p>
            <p class="metric-value">
              {{ overview?.runs_total?.toLocaleString() ?? 0 }}
            </p>
            <p class="metric-meta">Success rate {{ runSuccessRate }}%</p>
          </article>

          <article class="metric-item">
            <p class="metric-label">
              <span class="metric-dot bg-[#8B5CF6]"></span>
              Deliveries
            </p>
            <p class="metric-value">
              {{ overview?.notifications_sent?.toLocaleString() ?? 0 }}
            </p>
            <p class="metric-meta">Delivered {{ deliverySuccessRate }}%</p>
          </article>

          <article class="metric-item">
            <p class="metric-label">
              <span class="metric-dot bg-[#38BDF8]"></span>
              Unique Results
            </p>
            <p class="metric-value">
              {{ uniqueResultsViewed.toLocaleString() }}
            </p>
            <p class="metric-meta">{{ totalUiEvents }} UI events</p>
          </article>

          <article class="metric-item">
            <p class="metric-label">
              <span class="metric-dot bg-[#94A3B8]"></span>
              Top Channel
            </p>
            <p class="metric-value capitalize">
              {{ overview?.top_channel || '—' }}
            </p>
            <p class="metric-meta">{{ engagedChannels }} active channel(s)</p>
          </article>
        </div>
      </section>

      <section
        class="engagement-mono rounded-2xl border-strata-800/50 border bg-strata-900/45 overflow-hidden"
      >
        <div class="px-5 pt-4 pb-3">
          <div class="flex flex-col gap-3">
            <CanvasTabs v-model="activeTab" :tabs="tabs" />
            <div>
              <h2 class="text-sm font-semibold text-primary leading-tight">
                {{ activeTabConfig.title }}
              </h2>
              <p class="text-xs text-tertiary mt-1 leading-tight">{{ activeTabConfig.subtitle }}</p>
            </div>
          </div>
        </div>

        <div class="px-5 pb-5">
          <div v-if="engagementStore.loading" class="space-y-3">
            <div class="h-5 w-36 rounded shimmer" />
            <div class="rounded-lg shimmer" :style="{ height: chartHeight }" />
          </div>

          <div
            v-else-if="engagementStore.error"
            class="rounded-lg border border-error/25 bg-error/10 px-4 py-3"
          >
            <p class="text-sm text-error">{{ engagementStore.error }}</p>
          </div>

          <div v-else>
            <BaseChart :key="chartRenderKey" :option="activeChartOption" :height="chartHeight" />
          </div>
        </div>
      </section>
      </template>
    </div>
  </AppLayout>
</template>

<style scoped>
.engagement-mono {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
}

.metric-item {
  min-height: 82px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.metric-label {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  line-height: 1;
  color: rgb(148 163 184);
}

.metric-dot {
  width: 6px;
  height: 6px;
  border-radius: 9999px;
}

.metric-value {
  font-size: 30px;
  font-weight: 600;
  line-height: 1.1;
  color: rgb(248 250 252);
  font-variant-numeric: tabular-nums;
  margin-top: 0.4rem;
}

.metric-meta {
  font-size: 11px;
  line-height: 1;
  color: rgb(148 163 184);
  margin-top: 0.45rem;
}
</style>
