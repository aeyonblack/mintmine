<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { Activity, ArrowRight, BellRing, Gauge, Search } from 'lucide-vue-next'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import UsageMetricCard from '@/components/settings/UsageMetricCard.vue'
import { useBillingStore } from '@/stores/billing'
import { useToast } from '@/composables/useToast'
import { buildUpgradePath } from '@/utils/billingAccess'

const route = useRoute()
const billingStore = useBillingStore()
const { error: showErrorToast } = useToast()

const summary = computed(() => billingStore.summary)
const usage = computed(() => billingStore.usage)
const currentPlan = computed(() => billingStore.currentPlan)

const heading = computed(() => {
  if (currentPlan.value) return `${currentPlan.value.display_name} usage`
  return 'Usage'
})

const subheading = computed(() => {
  if (currentPlan.value) {
    return 'Track searches, active alerts, and alert runs against the limits included in your current billing period.'
  }
  return 'Usage becomes available once a paid plan is active.'
})

const detailLine = computed(() => {
  if (usage.value?.period_end) {
    return `Current period resets on ${formatDate(usage.value.period_end)}.`
  }
  if (summary.value?.trial_eligible) {
    return 'Start a plan to unlock usage tracking and billing-period quotas.'
  }
  return 'Limits are tied to the active subscription on this account.'
})

const primaryAction = computed(() => {
  if (summary.value?.subscription_status === 'active' && currentPlan.value?.slug === 'builder') {
    return {
      label: 'Upgrade plan',
      to: buildUpgradePath({ nextPath: route.fullPath, plan: 'pro', intent: 'usage' }),
    }
  }
  if (!currentPlan.value || summary.value?.subscription_status !== 'active') {
    return {
      label: 'View plans',
      to: buildUpgradePath({ nextPath: route.fullPath, plan: 'builder', intent: 'usage' }),
    }
  }
  return null
})

const usageMetrics = computed(() => {
  const metrics = new Map((usage.value?.metrics ?? []).map((metric) => [metric.metric_key, metric]))
  return [
    {
      key: 'search_requests',
      title: 'Searches used',
      icon: Search,
      used: metrics.get('search_requests')?.used ?? 0,
      limit: metrics.get('search_requests')?.limit ?? 0,
      remaining: metrics.get('search_requests')?.remaining ?? 0,
    },
    {
      key: 'alert_runs',
      title: 'Alert runs',
      icon: Activity,
      used: metrics.get('alert_runs')?.used ?? 0,
      limit: metrics.get('alert_runs')?.limit ?? 0,
      remaining: metrics.get('alert_runs')?.remaining ?? 0,
    },
    {
      key: 'active_alerts',
      title: 'Active alerts',
      icon: BellRing,
      used: metrics.get('active_alerts')?.used ?? 0,
      limit: metrics.get('active_alerts')?.limit ?? 0,
      remaining: metrics.get('active_alerts')?.remaining ?? 0,
    },
  ]
})

function formatDate(value: string | null): string {
  if (!value) return 'Not available'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return 'Not available'
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

onMounted(async () => {
  await Promise.all([
    billingStore.refreshSummary().catch((error) => {
      const message =
        error instanceof Error ? error.message : 'Unable to load your billing summary.'
      showErrorToast('Billing unavailable', message)
    }),
    billingStore.refreshUsage().catch((error) => {
      const message =
        error instanceof Error ? error.message : 'Unable to load your usage right now.'
      showErrorToast('Usage unavailable', message)
    }),
  ])
})
</script>

<template>
  <div class="space-y-10 text-primary">
    <section class="space-y-8 border-b border-strata-900 pb-10">
      <div class="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
        <div class="flex gap-5">
          <div class="flex h-14 w-14 shrink-0 items-start justify-center pt-1 text-primary">
            <Gauge :size="40" :stroke-width="1.6" />
          </div>

          <div class="space-y-3">
            <div class="space-y-1.5">
              <h1 class="text-3xl font-semibold tracking-tight text-primary sm:text-4xl">
                {{ heading }}
              </h1>
              <p class="text-lg leading-8 text-secondary">
                {{ subheading }}
              </p>
            </div>

            <p class="text-sm leading-6 text-tertiary">
              {{ detailLine }}
            </p>
          </div>
        </div>

        <RouterLink
          v-if="primaryAction"
          :to="primaryAction.to"
          class="inline-flex items-center gap-2 rounded-2xl bg-[var(--action-primary-bg)] px-5 py-3 text-sm font-semibold text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)]"
        >
          <span>{{ primaryAction.label }}</span>
          <ArrowRight :size="14" />
        </RouterLink>
      </div>
    </section>

    <section class="space-y-6">
      <SettingsSectionHeader title="Tracked limits" />

      <div
        v-if="billingStore.usageLoading && !usage"
        class="overflow-hidden rounded-3xl border border-strata-800 bg-surface"
      >
        <div class="grid divide-y divide-strata-800 lg:grid-cols-3 lg:divide-x lg:divide-y-0">
          <div v-for="index in 3" :key="index" class="px-5 py-5 lg:px-6 lg:py-6">
            <div class="space-y-4">
              <div class="h-10 w-10 rounded-xl shimmer" />
              <div class="h-5 w-28 rounded shimmer" />
              <div class="h-14 w-24 rounded shimmer" />
              <div class="h-2.5 w-full rounded shimmer" />
              <div class="h-4 w-32 rounded shimmer" />
            </div>
          </div>
        </div>
      </div>

      <div v-else-if="billingStore.usageError" class="space-y-2 border-t border-strata-900 pt-6">
        <p class="text-base font-medium text-primary">Unable to load usage</p>
        <p class="text-sm leading-6 text-secondary">
          {{ billingStore.usageError.message }}
        </p>
      </div>

      <div
        v-else
        class="overflow-hidden rounded-3xl border border-strata-800 bg-surface"
      >
        <div class="grid divide-y divide-strata-800 lg:grid-cols-3 lg:divide-x lg:divide-y-0">
          <UsageMetricCard
            v-for="metric in usageMetrics"
            :key="metric.key"
            :title="metric.title"
            :icon="metric.icon"
            :used="metric.used"
            :limit="metric.limit"
            :remaining="metric.remaining"
            :bordered="false"
          />
        </div>
      </div>
    </section>
  </div>
</template>
