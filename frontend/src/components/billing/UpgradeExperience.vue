<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, CreditCard, ExternalLink, LoaderCircle } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { useBillingStore } from '@/stores/billing'
import { useToast } from '@/composables/useToast'
import type { BillingPlan } from '@/types/billing'
import { isApiError } from '@/types/api'
import { buildUpgradePath, sanitizeInternalPath } from '@/utils/billingAccess'

const props = withDefaults(
  defineProps<{
    embedded?: boolean
    autoStartCheckout?: boolean
    showReturnLink?: boolean
  }>(),
  {
    embedded: false,
    autoStartCheckout: false,
    showReturnLink: true,
  },
)

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const billingStore = useBillingStore()
const { success: showSuccessToast, error: showErrorToast, info: showInfoToast } = useToast()

const checkoutPlanSlug = ref<string | null>(null)
const checkoutFlowHandled = ref(false)

const currentPlan = computed(() => billingStore.currentPlan)
const availablePlans = computed(() =>
  [...billingStore.availablePlans].sort((left, right) => left.price_cents - right.price_cents),
)
const selectedPlanSlug = computed(() =>
  typeof route.query.plan === 'string' ? route.query.plan.toLowerCase() : null,
)
const nextPath = computed(() => sanitizeInternalPath(route.query.next))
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

function formatCurrency(amountCents: number, currency = 'USD'): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    minimumFractionDigits: 2,
  }).format(amountCents / 100)
}

function formatStatusLabel(value: string | null | undefined): string {
  if (!value) return 'Not active'
  return value.replace(/_/g, ' ')
}

function featureLabel(): string {
  if (intent.value === 'search') return 'Search'
  if (intent.value === 'alerts') return 'Alerts'
  if (intent.value === 'inbox') return 'Inbox'
  if (intent.value === 'engagement') return 'Engagement analytics'
  if (intent.value === 'reviews') return 'Review mining'
  return 'This feature'
}

const headline = computed(() => {
  if (billingStore.summary?.subscription_status === 'past_due') return 'Your billing needs attention'
  if (billingStore.summary?.subscription_status === 'cancelled') return 'Your subscription is scheduled to end'
  if (billingStore.summary?.subscription_status === 'expired') return 'Your access has paused'
  if (reason.value === 'quota_exceeded') return `${featureLabel()} hit the current plan limit`
  if (reason.value === 'feature_not_available') return `${featureLabel()} needs a higher plan`
  return `Unlock ${featureLabel()}`
})

const bodyCopy = computed(() => {
  if (billingStore.summary?.subscription_status === 'past_due') {
    return 'Update payment details or choose a new plan to restore full workspace access immediately.'
  }
  if (billingStore.summary?.subscription_status === 'cancelled') {
    return 'Your workspace is still visible, but protected actions now route through billing until you restart a plan.'
  }
  if (billingStore.summary?.subscription_status === 'expired') {
    return 'Keep momentum by restarting a plan. Search, alerts, inbox, and engagement unlock the moment billing is active again.'
  }
  if (reason.value === 'quota_exceeded' && metricKey.value && used.value && limit.value) {
    return `${featureLabel()} used ${used.value} of ${limit.value} ${metricKey.value.replace(/_/g, ' ')}. Upgrade to keep going without reducing scope.`
  }
  if (reason.value === 'feature_not_available') {
    return `${featureLabel()} is available on a higher plan. Upgrade now to continue from the same workflow instead of backing out and starting over.`
  }
  return 'The workspace stays visible, but paid actions unlock only with an active plan. Pick the plan that fits the amount of search and alert capacity you need.'
})

const summaryLine = computed(() => {
  if (!billingStore.summary) return null
  if (!currentPlan.value) return 'No active subscription on this account.'

  const planName = currentPlan.value.display_name
  const status = formatStatusLabel(billingStore.summary.subscription_status)
  if (billingStore.summary.subscription_status === 'active') {
    return `${planName} is active. Upgrade paths stay available if you need more room.`
  }
  return `${planName} is currently ${status.toLowerCase()}.`
})

function planHighlights(plan: BillingPlan): string[] {
  const sources = plan.sources
    .map((source) => {
      if (source === 'hackernews') return 'Hacker News'
      if (source === 'producthunt') return 'Product Hunt'
      return source.charAt(0).toUpperCase() + source.slice(1)
    })
    .join(', ')

  return [
    `${plan.limits.search_units_per_period.toLocaleString()} search units`,
    `${plan.limits.active_alerts} active alerts`,
    `${plan.limits.alert_runs_per_period.toLocaleString()} alert runs`,
    `${plan.limits.history_retention_days} days of history`,
    `${sources} sources`,
    plan.features.realtime_alerts ? 'Realtime alerts included' : 'Scheduled alerts',
  ]
}

function getPlanActionLabel(plan: BillingPlan): string {
  if (plan.current && billingStore.summary?.subscription_status === 'active') return 'Current plan'
  if (billingStore.summary?.subscription_status === 'past_due') return 'Fix billing'
  if (plan.current && billingStore.summary?.customer_portal_available) return 'Manage plan'
  if (!currentPlan.value) return `Start ${plan.display_name}`
  if (currentPlan.value.price_cents < plan.price_cents) return `Upgrade to ${plan.display_name}`
  return billingStore.summary?.customer_portal_available ? 'Manage plan' : `Choose ${plan.display_name}`
}

function shouldOpenPortal(plan: BillingPlan): boolean {
  if (!billingStore.summary?.customer_portal_available) return false
  if (billingStore.summary.subscription_status === 'past_due') return true
  if (plan.current) return true
  return Boolean(currentPlan.value && currentPlan.value.price_cents >= plan.price_cents)
}

function buildReturnPath(checkoutState: 'success' | 'cancelled', planSlug: string): string {
  return buildUpgradePath({
    nextPath: nextPath.value,
    plan: planSlug,
    reason: reason.value,
    intent: intent.value,
    metricKey: metricKey.value,
    used: used.value,
    limit: limit.value,
    checkout: checkoutState,
  })
}

async function clearCheckoutQuery() {
  await router.replace({
    path: route.path,
    query: Object.fromEntries(
      Object.entries(route.query).filter(([key]) => key !== 'checkout' && key !== 'plan'),
    ),
  })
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

async function handleCheckout(planSlug: string) {
  if (checkoutPlanSlug.value) return
  checkoutPlanSlug.value = planSlug
  try {
    const response = await billingStore.startCheckout({
      plan_slug: planSlug,
      success_path: buildReturnPath('success', planSlug),
      cancel_path: buildReturnPath('cancelled', planSlug),
    })
    window.location.assign(response.checkout_url)
  } catch (error) {
    const message =
      isApiError(error) && error.message
        ? error.message
        : error instanceof Error
          ? error.message
          : 'Unable to start checkout right now.'
    showErrorToast('Checkout failed', message)
    await clearCheckoutQuery()
  } finally {
    checkoutPlanSlug.value = null
  }
}

async function handlePlanAction(plan: BillingPlan) {
  if (shouldOpenPortal(plan)) {
    await handlePortal()
    return
  }
  await handleCheckout(plan.slug)
}

async function handleReturn() {
  if (nextPath.value) {
    await router.push(nextPath.value)
    return
  }
  await router.push('/home/search')
}

async function handleCheckoutReturnFlow() {
  const checkoutState = typeof route.query.checkout === 'string' ? route.query.checkout : null
  if (!checkoutState || checkoutFlowHandled.value) return
  checkoutFlowHandled.value = true

  if (props.autoStartCheckout && checkoutState === 'start' && selectedPlanSlug.value) {
    await handleCheckout(selectedPlanSlug.value)
    return
  }

  if (checkoutState === 'success') {
    try {
      await Promise.all([authStore.ensureAppUser(true), billingStore.refreshAll()])
    } catch (error) {
      const message =
        error instanceof Error ? error.message : 'Your checkout completed, but billing is still syncing.'
      showInfoToast('Billing sync in progress', message)
    }
    showSuccessToast('Subscription updated', 'Your plan is active. You can continue where you left off.')

    if (nextPath.value) {
      await router.replace(nextPath.value)
      return
    }
    await clearCheckoutQuery()
    return
  }

  if (checkoutState === 'cancelled') {
    showInfoToast('Checkout cancelled', 'You can restart checkout at any time.')
    await clearCheckoutQuery()
  }
}

onMounted(async () => {
  if (!billingStore.summary) {
    try {
      await billingStore.refreshSummary()
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Unable to load plans right now.'
      showErrorToast('Billing unavailable', message)
    }
  }

  await handleCheckoutReturnFlow()
})
</script>

<template>
  <section
    class="upgrade-experience"
    :class="embedded ? 'space-y-10' : 'min-h-screen bg-base text-primary px-6 py-10 lg:px-10'"
  >
    <div class="mx-auto w-full" :class="embedded ? 'max-w-none' : 'max-w-6xl'">
      <div v-if="showReturnLink && !embedded" class="mb-8">
        <button
          type="button"
          class="inline-flex items-center gap-2 text-sm text-secondary hover:text-primary transition-colors"
          @click="handleReturn"
        >
          <ArrowLeft :size="14" />
          <span>Back to workspace</span>
        </button>
      </div>

      <div class="grid gap-10 xl:grid-cols-[minmax(0,1.15fr)_minmax(360px,0.85fr)] xl:gap-12">
        <div class="space-y-8">
          <div class="space-y-4">
            <p class="text-[11px] uppercase tracking-[0.24em] text-secondary">
              Billing access
            </p>
            <h1 class="max-w-3xl text-4xl font-semibold tracking-tight text-primary sm:text-5xl">
              {{ headline }}
            </h1>
            <p class="max-w-2xl text-base leading-7 text-secondary sm:text-lg">
              {{ bodyCopy }}
            </p>
          </div>

          <div class="grid gap-4 border-y border-secondary/70 py-5 sm:grid-cols-3">
            <div>
              <p class="text-[11px] uppercase tracking-[0.18em] text-tertiary">Feature</p>
              <p class="mt-2 text-sm font-medium text-primary">{{ featureLabel() }}</p>
            </div>
            <div>
              <p class="text-[11px] uppercase tracking-[0.18em] text-tertiary">Current state</p>
              <p class="mt-2 text-sm font-medium text-primary">
                {{ formatStatusLabel(billingStore.summary?.subscription_status) }}
              </p>
            </div>
            <div>
              <p class="text-[11px] uppercase tracking-[0.18em] text-tertiary">Recommended move</p>
              <p class="mt-2 text-sm font-medium text-primary">
                {{
                  selectedPlanSlug
                    ? `Choose ${selectedPlanSlug.charAt(0).toUpperCase()}${selectedPlanSlug.slice(1)}`
                    : 'Activate a plan'
                }}
              </p>
            </div>
          </div>

          <div v-if="summaryLine" class="max-w-2xl">
            <p class="text-sm leading-6 text-secondary">{{ summaryLine }}</p>
          </div>

          <div
            v-if="billingStore.summary?.customer_portal_available"
            class="flex flex-wrap items-center gap-3"
          >
            <button
              type="button"
              class="inline-flex items-center gap-2 rounded-full bg-white px-5 py-2.5 text-sm font-semibold text-black transition-colors hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-50"
              :disabled="billingStore.portalLoading"
              @click="handlePortal"
            >
              <LoaderCircle v-if="billingStore.portalLoading" :size="14" class="animate-spin" />
              <ExternalLink v-else :size="14" />
              <span>{{
                billingStore.summary?.subscription_status === 'past_due'
                  ? 'Update payment method'
                  : 'Manage billing'
              }}</span>
            </button>
            <p class="text-sm text-secondary">
              Customer portal links are generated fresh each time for security.
            </p>
          </div>
        </div>

        <div class="space-y-5">
          <article
            v-for="plan in availablePlans"
            :key="plan.slug"
            class="group relative overflow-hidden border-b border-secondary/70 pb-5 last:border-b-0"
          >
            <div
              class="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-white/12 to-transparent"
            />
            <div class="flex items-start justify-between gap-4">
              <div class="space-y-2">
                <div class="flex items-center gap-2">
                  <h2 class="text-2xl font-semibold text-primary">{{ plan.display_name }}</h2>
                  <span
                    v-if="plan.current"
                    class="rounded-full bg-surface-inset px-2.5 py-1 text-[11px] font-semibold uppercase tracking-[0.18em] text-secondary"
                  >
                    Current
                  </span>
                </div>
                <p class="text-sm text-secondary">
                  {{ formatCurrency(plan.price_cents) }} / {{ plan.billing_interval }}
                </p>
              </div>

              <button
                type="button"
                class="inline-flex min-w-[140px] items-center justify-center gap-2 rounded-full px-4 py-2.5 text-sm font-semibold transition-colors disabled:cursor-not-allowed disabled:opacity-50"
                :class="
                  plan.current && billingStore.summary?.subscription_status === 'active'
                    ? 'bg-strata-900 text-secondary'
                    : selectedPlanSlug === plan.slug
                      ? 'bg-[var(--action-primary-bg)] text-[var(--action-primary-text)] hover:bg-[var(--action-primary-bg-hover)]'
                      : 'bg-surface-inset text-primary hover:bg-surface-hover'
                "
                :disabled="
                  checkoutPlanSlug === plan.slug ||
                  (plan.current && billingStore.summary?.subscription_status === 'active')
                "
                @click="handlePlanAction(plan)"
              >
                <LoaderCircle v-if="checkoutPlanSlug === plan.slug" :size="14" class="animate-spin" />
                <CreditCard v-else-if="!shouldOpenPortal(plan)" :size="14" />
                <ExternalLink v-else :size="14" />
                <span>{{ getPlanActionLabel(plan) }}</span>
              </button>
            </div>

            <ul class="mt-5 grid gap-2 text-sm text-secondary sm:grid-cols-2">
              <li
                v-for="highlight in planHighlights(plan)"
                :key="highlight"
                class="flex items-start gap-2"
              >
                <span class="mt-[5px] h-1.5 w-1.5 rounded-full bg-info-300" />
                <span>{{ highlight }}</span>
              </li>
            </ul>
          </article>
        </div>
      </div>
    </div>
  </section>
</template>
