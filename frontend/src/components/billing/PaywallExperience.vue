<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  ArrowLeft,
  Crown,
  Layers3,
  Mail,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Zap,
} from 'lucide-vue-next'
import PlanCard from '@/components/billing/PlanCard.vue'
import PricingToggle from '@/components/billing/PricingToggle.vue'
import TrustBadge from '@/components/billing/TrustBadge.vue'
import { useToast } from '@/composables/useToast'
import { useBillingStore } from '@/stores/billing'
import type { BillingPlan } from '@/types/billing'
import { isApiError } from '@/types/api'
import {
  buildSettingsBillingPath,
  buildUpgradePath,
  sanitizeInternalPath,
} from '@/utils/billingAccess'
import {
  billingNote,
  cadenceLabel,
  displayPriceCents,
  normalizeBillingPeriod,
  yearlySavingsPercent,
  type BillingPeriod,
} from '@/utils/billingPricing'

withDefaults(
  defineProps<{
    embedded?: boolean
    showReturnLink?: boolean
  }>(),
  {
    embedded: false,
    showReturnLink: true,
  },
)

const route = useRoute()
const router = useRouter()
const billingStore = useBillingStore()
const { error: showErrorToast } = useToast()

const selectedAudience = ref<'individual' | 'team'>('individual')
const selectedPeriod = ref<BillingPeriod>(normalizeBillingPeriod(route.query.period))

const summary = computed(() => billingStore.summary)
const currentPlan = computed(() => billingStore.currentPlan)
const availablePlans = computed(() =>
  [...billingStore.availablePlans].sort((left, right) => left.price_cents - right.price_cents),
)
const nextPath = computed(() => sanitizeInternalPath(route.query.next))
const routePlanSlug = computed(() =>
  typeof route.query.plan === 'string' ? route.query.plan.toLowerCase() : null,
)
const reason = computed(() =>
  typeof route.query.reason === 'string' ? route.query.reason.toLowerCase() : null,
)
const intent = computed(() =>
  typeof route.query.intent === 'string' ? route.query.intent.toLowerCase() : null,
)
const metricKey = computed(() =>
  typeof route.query.metric_key === 'string' ? route.query.metric_key.toLowerCase() : null,
)
const used = computed(() => (typeof route.query.used === 'string' ? route.query.used : null))
const limit = computed(() => (typeof route.query.limit === 'string' ? route.query.limit : null))
const trialEligible = computed(() => Boolean(summary.value?.trial_eligible))

const audienceOptions = computed(() => [
  { value: 'individual', label: 'Individual' },
  { value: 'team', label: 'Team and Enterprise' },
])

const recommendedPlanSlug = computed(() => {
  if (routePlanSlug.value) return routePlanSlug.value
  if (summary.value?.subscription_status === 'active' && currentPlan.value?.slug === 'builder') {
    return 'pro'
  }
  if (reason.value === 'feature_not_available' || reason.value === 'quota_exceeded') {
    return 'pro'
  }
  return 'pro'
})

const trustItems = computed(() => {
  const items = []

  if (trialEligible.value) {
    items.push({
      icon: Sparkles,
      label: '3-day free trial on your first checkout',
    })
  }

  items.push(
    {
      icon: ShieldCheck,
      label: '14-day refund guarantee',
    },
    {
      icon: RefreshCw,
      label: 'Cancel anytime',
    },
  )

  return items
})

const headerTitle = computed(() => 'Plans that keep your signal moving')
const headerCopy = computed(() => {
  if (summary.value?.subscription_status === 'past_due') {
    return 'Restore billing, pick the plan that fits, and keep working without losing context.'
  }
  if (
    summary.value?.subscription_status === 'cancelled' ||
    summary.value?.subscription_status === 'expired'
  ) {
    return 'Your workspace is still here. Restart the plan you want and continue from where you stopped.'
  }
  if (summary.value?.subscription_status === 'active' && currentPlan.value?.slug === 'pro') {
    return 'You are already on the highest plan. Review what is included or jump straight into billing management.'
  }
  return 'Unlock search, alerts, and longer history the moment you are ready to act.'
})

function formatCurrency(amountCents: number, currency = 'USD'): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    minimumFractionDigits: amountCents % 100 === 0 ? 0 : 2,
    maximumFractionDigits: 2,
  }).format(amountCents / 100)
}

function planSubtitle(plan: BillingPlan): string {
  if (plan.slug === 'pro')
    return 'Keep a larger working buffer for search, alerts, and saved history.'
  return 'Get the core workflow in place with enough room for steady weekly research.'
}

function planFeatureIntro(plan: BillingPlan): string {
  if (plan.slug === 'pro') return 'Everything in Builder, plus:'
  return 'Everything you need to get started:'
}

function planFeatures(plan: BillingPlan): string[] {
  if (plan.slug === 'pro') {
    return [
      `${plan.limits.search_units_per_period.toLocaleString()} search units every month`,
      `${plan.limits.active_alerts.toLocaleString()} active alerts with realtime delivery`,
      `${plan.limits.alert_runs_per_period.toLocaleString()} automated alert runs every month`,
      `${plan.limits.history_retention_days} days of saved history`,
      'Everything in Builder, plus more room for search and alert workflows',
    ]
  }

  return [
    `${plan.limits.search_units_per_period.toLocaleString()} search units every month`,
    `${plan.limits.active_alerts.toLocaleString()} active alerts and ${plan.limits.alert_runs_per_period.toLocaleString()} runs`,
    `${plan.limits.history_retention_days} days of saved history`,
    'Reddit, Hacker News, and Product Hunt sources',
    'Email alert delivery at launch',
  ]
}

function planBadge(plan: BillingPlan): string | null {
  if (plan.current) return null
  if (plan.slug === recommendedPlanSlug.value) return 'Recommended'
  return null
}

function shouldOpenPortal(plan: BillingPlan): boolean {
  if (!summary.value?.customer_portal_available) return false
  if (summary.value.subscription_status === 'past_due' && plan.current) return true
  return Boolean(plan.current)
}

function planButtonLabel(plan: BillingPlan): string {
  if (shouldOpenPortal(plan)) {
    return summary.value?.subscription_status === 'past_due' ? 'Fix billing' : 'Manage billing'
  }
  if (plan.slug === 'pro') return 'Get Pro plan'
  return 'Get Builder plan'
}

function planButtonCopy(plan: BillingPlan): string | null {
  if (shouldOpenPortal(plan)) {
    return 'Open the billing portal to manage renewal, invoices, and payment details.'
  }
  if (trialEligible.value && selectedPeriod.value === 'month') {
    return `Start with 3 days free, then ${formatCurrency(plan.price_cents)}/month`
  }
  if (selectedPeriod.value === 'year') {
    return `Save ${yearlySavingsPercent(plan)}% when billed annually`
  }
  return 'Cancel anytime'
}

function reviewPath(planSlug: string): string {
  const routeOptions = {
    nextPath: nextPath.value,
    plan: planSlug,
    reason: reason.value,
    intent: intent.value,
    metricKey: metricKey.value,
    used: used.value,
    limit: limit.value,
    period: selectedPeriod.value,
  }

  if (route.path.startsWith('/settings/billing')) {
    return buildSettingsBillingPath({
      view: 'review',
      ...routeOptions,
    })
  }

  return buildUpgradePath({
    view: 'review',
    ...routeOptions,
  })
}

async function syncPeriodQuery(period: BillingPeriod) {
  const query = {
    ...route.query,
    period,
  }
  await router.replace({ path: route.path, query })
}

async function handlePortal() {
  try {
    const response = await billingStore.createPortalLink()
    window.location.assign(response.url)
  } catch (error) {
    const message =
      isApiError(error) && error.message
        ? error.message
        : error instanceof Error
          ? error.message
          : 'Unable to open the billing portal right now.'
    showErrorToast('Portal unavailable', message)
  }
}

async function handlePlanCardAction(plan: BillingPlan) {
  if (shouldOpenPortal(plan)) {
    await handlePortal()
    return
  }

  await router.push(reviewPath(plan.slug))
}

async function handleReturn() {
  if (nextPath.value) {
    await router.push(nextPath.value)
    return
  }
  await router.push('/home/search')
}

watch(
  () => route.query.period,
  (value) => {
    selectedPeriod.value = normalizeBillingPeriod(value)
  },
)

watch(selectedPeriod, (value) => {
  void syncPeriodQuery(value)
})

onMounted(async () => {
  if (!billingStore.summary) {
    try {
      await billingStore.refreshSummary()
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Unable to load billing summary.'
      showErrorToast('Billing unavailable', message)
    }
  }
})
</script>

<template>
  <section
    class="text-primary"
    :class="embedded ? 'space-y-12' : 'min-h-screen bg-base px-6 py-10 lg:px-10'"
  >
    <div class="mx-auto w-full" :class="embedded ? 'max-w-none' : 'max-w-[1320px]'">
      <div v-if="showReturnLink && !embedded" class="mb-10">
        <button
          type="button"
          class="inline-flex items-center gap-2 text-sm text-secondary transition-colors hover:text-primary"
          @click="handleReturn"
        >
          <ArrowLeft :size="15" />
          <span>Back to workspace</span>
        </button>
      </div>

      <div v-if="billingStore.summaryLoading && !summary" class="space-y-8">
        <div class="mx-auto max-w-3xl space-y-4 text-center">
          <div class="mx-auto h-14 w-96 max-w-full rounded shimmer" />
          <div class="mx-auto h-6 w-[520px] max-w-full rounded shimmer" />
        </div>
        <div class="grid gap-6 lg:grid-cols-2">
          <div class="h-[540px] rounded-[32px] shimmer" />
          <div class="h-[540px] rounded-[32px] shimmer" />
        </div>
      </div>

      <template v-else>
        <header class="mx-auto max-w-3xl space-y-4 text-center">
          <h1 class="font-serif text-5xl font-semibold tracking-tight text-primary sm:text-6xl">
            {{ headerTitle }}
          </h1>
          <p class="mx-auto max-w-2xl text-lg leading-8 text-secondary">
            {{ headerCopy }}
          </p>
        </header>

        <div class="mt-8 space-y-4">
          <div class="flex justify-center">
            <PricingToggle v-model="selectedAudience" :options="audienceOptions" />
          </div>
        </div>

        <section v-if="selectedAudience === 'individual'" class="mt-10 space-y-8">
          <div class="grid gap-6 xl:grid-cols-2">
            <PlanCard
              v-for="plan in availablePlans"
              :key="plan.slug"
              :icon="plan.slug === 'pro' ? Crown : Zap"
              :name="plan.display_name"
              :subtitle="planSubtitle(plan)"
              :price="formatCurrency(displayPriceCents(plan, selectedPeriod))"
              :cadence-label="cadenceLabel(selectedPeriod)"
              :billing-note="billingNote(selectedPeriod)"
              :feature-intro="planFeatureIntro(plan)"
              :features="planFeatures(plan)"
              :badge="planBadge(plan)"
              :current="Boolean(plan.current)"
              :highlighted="plan.slug === recommendedPlanSlug"
              :cta-label="planButtonLabel(plan)"
              :cta-supporting-copy="planButtonCopy(plan)"
              @cta="handlePlanCardAction(plan)"
            />
          </div>

          <div class="flex flex-wrap items-center justify-center gap-3">
            <TrustBadge
              v-for="item in trustItems"
              :key="item.label"
              :icon="item.icon"
              :label="item.label"
            />
          </div>

          <p class="text-center text-sm leading-7 text-tertiary">
            Taxes are calculated at checkout. MintMine offers a 14-day refund guarantee after a paid
            subscription starts.
          </p>
        </section>

        <section v-else class="mx-auto mt-10 max-w-[980px]">
          <div
            class="rounded-[32px] border border-strata-800 bg-surface px-8 py-8 sm:px-10 sm:py-10"
          >
            <div class="max-w-3xl space-y-5">
              <div
                class="flex h-16 w-16 items-center justify-center rounded-[22px] border border-strata-700 bg-surface-inset"
              >
                <Layers3 :size="28" class="text-primary" />
              </div>
              <div class="space-y-2">
                <h2 class="text-4xl font-semibold tracking-tight text-primary">
                  Need a custom quota or rollout plan for your team?
                </h2>
                <p class="text-lg leading-8 text-secondary">
                  We can put together a custom quota, shared setup support, and a billing flow that
                  matches how your team operates.
                </p>
              </div>
              <a
                href="mailto:hi@mintmine.dev?subject=MintMine%20Team%20Plan"
                class="inline-flex items-center gap-2 rounded-[18px] bg-[var(--action-primary-bg)] px-5 py-4 text-base font-medium text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)]"
              >
                <Mail :size="16" />
                <span>Contact sales</span>
              </a>
            </div>
          </div>
        </section>
      </template>
    </div>
  </section>
</template>
