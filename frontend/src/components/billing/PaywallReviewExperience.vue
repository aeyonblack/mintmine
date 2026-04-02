<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, ExternalLink } from 'lucide-vue-next'
import PaywallCheckoutPreview from '@/components/billing/PaywallCheckoutPreview.vue'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import { useBillingStore } from '@/stores/billing'
import type { BillingPlan } from '@/types/billing'
import { isApiError } from '@/types/api'
import {
  buildSettingsBillingPath,
  buildUpgradePath,
  sanitizeInternalPath,
} from '@/utils/billingAccess'
import {
  normalizeBillingPeriod,
  periodCheckoutAvailable,
  reviewPriceCents,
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
const authStore = useAuthStore()
const billingStore = useBillingStore()
const { success: showSuccessToast, error: showErrorToast, info: showInfoToast } = useToast()

const checkoutPlanSlug = ref<string | null>(null)
const checkoutFlowHandled = ref(false)
const selectedPeriod = ref<BillingPeriod>(normalizeBillingPeriod(route.query.period))

const summary = computed(() => billingStore.summary)
const currentPlan = computed(() => billingStore.currentPlan)
const availablePlans = computed(() =>
  [...billingStore.availablePlans].sort((left, right) => left.price_cents - right.price_cents),
)
const nextPath = computed(() => sanitizeInternalPath(route.query.next))
const selectedPlanSlug = computed(() =>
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

const recommendedPlanSlug = computed(() => {
  if (selectedPlanSlug.value) return selectedPlanSlug.value
  if (summary.value?.subscription_status === 'active' && currentPlan.value?.slug === 'builder') {
    return 'pro'
  }
  if (reason.value === 'feature_not_available' || reason.value === 'quota_exceeded') {
    return 'pro'
  }
  return 'pro'
})

const selectedPlan = computed<BillingPlan | null>(() => {
  const slug = selectedPlanSlug.value ?? recommendedPlanSlug.value
  return availablePlans.value.find((plan) => plan.slug === slug) ?? null
})

const cadenceOptions = computed(() => {
  if (!selectedPlan.value) return []

  return [
    {
      value: 'month',
      label: 'Monthly',
      priceLabel: `${formatCurrency(selectedPlan.value.price_cents)}/month + tax`,
      note:
        trialEligible.value
          ? '3-day free trial, then billed monthly'
          : 'Billed monthly',
      disabled: !selectedPlan.value.monthly_checkout_available,
    },
    {
      value: 'year',
      label: 'Yearly',
      priceLabel: `${formatCurrency(reviewPriceCents(selectedPlan.value, 'year'))}/year + tax`,
      note: 'Charged once per year',
      badge: `Save ${yearlySavingsPercent(selectedPlan.value)}%`,
      disabled: !selectedPlan.value.yearly_checkout_available,
    },
  ]
})

function formatCurrency(amountCents: number, currency = 'USD'): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    minimumFractionDigits: amountCents % 100 === 0 ? 0 : 2,
    maximumFractionDigits: 2,
  }).format(amountCents / 100)
}

function plansPath(): string {
  const routeOptions = {
    nextPath: nextPath.value,
    plan: selectedPlan.value?.slug ?? null,
    reason: reason.value,
    intent: intent.value,
    metricKey: metricKey.value,
    used: used.value,
    limit: limit.value,
    period: selectedPeriod.value,
  }

  if (route.path.startsWith('/settings/billing')) {
    return buildSettingsBillingPath({
      view: 'summary',
      ...routeOptions,
    })
  }

  return buildUpgradePath({
    view: 'plans',
    ...routeOptions,
  })
}

function reviewPath(checkoutState?: 'success' | 'cancelled' | null): string {
  const routeOptions = {
    nextPath: nextPath.value,
    plan: selectedPlan.value?.slug ?? null,
    reason: reason.value,
    intent: intent.value,
    metricKey: metricKey.value,
    used: used.value,
    limit: limit.value,
    period: selectedPeriod.value,
    checkout: checkoutState ?? null,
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

function checkoutButtonLabel(): string {
  if (!selectedPlan.value) return 'Continue to checkout'
  if (trialEligible.value && selectedPeriod.value === 'month') {
    return `Start ${selectedPlan.value.display_name} free trial`
  }
  return `Continue with ${selectedPlan.value.display_name}`
}

function lineItemAmount(): string {
  if (!selectedPlan.value) return '$0'
  return formatCurrency(reviewPriceCents(selectedPlan.value, selectedPeriod.value))
}

function subtotalAmount(): string {
  if (!selectedPlan.value) return '$0'
  return formatCurrency(reviewPriceCents(selectedPlan.value, selectedPeriod.value))
}

function taxLabel(): string {
  if (trialEligible.value && selectedPeriod.value === 'month') {
    return 'Added when the trial converts'
  }
  return 'Calculated at checkout'
}

function dueTodayAmount(): string {
  if (!selectedPlan.value) return '$0'
  if (trialEligible.value && selectedPeriod.value === 'month') return '$0'
  return `${formatCurrency(reviewPriceCents(selectedPlan.value, selectedPeriod.value))} + tax`
}

function dueTodayCaption(): string | null {
  if (!selectedPlan.value) return null
  if (trialEligible.value && selectedPeriod.value === 'month') {
    return `3-day free trial applied. Your first charge will be ${formatCurrency(selectedPlan.value.price_cents)}/month plus tax if you keep the plan after the trial ends.`
  }
  return null
}

function renewalCopy(): string {
  if (!selectedPlan.value) return ''

  if (trialEligible.value && selectedPeriod.value === 'month') {
    return `Your 3-day free trial starts after checkout. Unless you cancel before it ends, you will be charged ${formatCurrency(selectedPlan.value.price_cents)}/month plus applicable tax on each renewal.`
  }

  if (selectedPeriod.value === 'year') {
    return `Your subscription renews automatically every year until you cancel. You will be charged ${formatCurrency(reviewPriceCents(selectedPlan.value, 'year'))}/year plus applicable tax on each renewal.`
  }

  return `Your subscription renews automatically every month until you cancel. You will be charged ${formatCurrency(selectedPlan.value.price_cents)}/month plus applicable tax on each renewal.`
}

async function clearCheckoutQuery() {
  await router.replace({
    path: route.path,
    query: Object.fromEntries(Object.entries(route.query).filter(([key]) => key !== 'checkout')),
  })
}

async function syncPeriodQuery(period: BillingPeriod) {
  await router.replace({
    path: route.path,
    query: {
      ...route.query,
      period,
    },
  })
}

async function handleReturn() {
  await router.push(plansPath())
}

async function handleCheckout() {
  if (!selectedPlan.value || checkoutPlanSlug.value) return

  if (!periodCheckoutAvailable(selectedPlan.value, selectedPeriod.value)) {
    showInfoToast(
      'Billing cadence unavailable',
      'The selected billing cadence is not configured for checkout yet.',
    )
    return
  }

  checkoutPlanSlug.value = selectedPlan.value.slug
  try {
    const response = await billingStore.startCheckout({
      plan_slug: selectedPlan.value.slug,
      billing_period: selectedPeriod.value,
      success_path: reviewPath('success'),
      cancel_path: reviewPath('cancelled'),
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
  } finally {
    checkoutPlanSlug.value = null
  }
}

async function handleCheckoutReturnFlow() {
  const checkoutState = typeof route.query.checkout === 'string' ? route.query.checkout : null
  if (!checkoutState || checkoutFlowHandled.value) return
  checkoutFlowHandled.value = true

  if (checkoutState === 'start') {
    await clearCheckoutQuery()
    return
  }

  if (checkoutState === 'success') {
    try {
      await Promise.all([authStore.ensureAppUser(true), billingStore.refreshSummary()])
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : 'Your checkout completed, but billing is still syncing.'
      showInfoToast('Billing sync in progress', message)
    }
    showSuccessToast('Plan activated', 'Your workspace is unlocked. Continue where you left off.')

    if (nextPath.value) {
      await router.replace(nextPath.value)
      return
    }

    await router.replace(plansPath())
    return
  }

  if (checkoutState === 'cancelled') {
    showInfoToast(
      'Checkout cancelled',
      'You can review the plan and restart checkout whenever you are ready.',
    )
    await clearCheckoutQuery()
  }
}

watch(
  () => route.query.period,
  (value) => {
    const nextPeriod = normalizeBillingPeriod(value)
    if (selectedPlan.value && !periodCheckoutAvailable(selectedPlan.value, nextPeriod)) {
      selectedPeriod.value = 'month'
      return
    }
    selectedPeriod.value = nextPeriod
  },
)

watch(selectedPeriod, (value) => {
  void syncPeriodQuery(value)
})

watch(
  selectedPlan,
  (plan) => {
    if (!plan) return
    if (!periodCheckoutAvailable(plan, selectedPeriod.value)) {
      selectedPeriod.value = 'month'
    }
  },
  { immediate: true },
)

onMounted(async () => {
  if (!billingStore.summary) {
    try {
      await billingStore.refreshSummary()
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Unable to load billing summary.'
      showErrorToast('Billing unavailable', message)
    }
  }

  await handleCheckoutReturnFlow()
})
</script>

<template>
  <section
    class="text-primary"
    :class="embedded ? 'space-y-12' : 'min-h-screen bg-base px-6 py-10 lg:px-10'"
  >
    <div class="mx-auto w-full" :class="embedded ? 'max-w-none' : 'max-w-[1320px]'">
      <div class="mb-10">
        <button
          type="button"
          class="inline-flex items-center gap-2 text-sm text-secondary transition-colors hover:text-primary"
          @click="handleReturn"
        >
          <ArrowLeft :size="15" />
          <span>Back to plans</span>
        </button>
      </div>

      <div v-if="billingStore.summaryLoading && !summary" class="space-y-8">
        <div class="mx-auto max-w-3xl space-y-4">
          <div class="h-14 w-80 max-w-full rounded shimmer" />
          <div class="h-6 w-[420px] max-w-full rounded shimmer" />
        </div>
        <div class="h-[620px] rounded-[32px] shimmer" />
      </div>

      <div v-else-if="selectedPlan" class="space-y-10">
        <header class="max-w-3xl space-y-3">
          <h1 class="text-5xl font-semibold tracking-tight text-primary sm:text-6xl">
            {{ selectedPlan.display_name }} plan
          </h1>
          <p class="max-w-2xl text-lg leading-8 text-secondary">
            Review your billing cadence, confirm the renewal terms, and continue to secure checkout
            when you are ready.
          </p>
        </header>

        <PaywallCheckoutPreview
          :plan-name="selectedPlan.display_name"
          :cadence-options="cadenceOptions"
          :selected-cadence="selectedPeriod"
          :line-item-amount="lineItemAmount()"
          :subtotal-amount="subtotalAmount()"
          :tax-label="taxLabel()"
          :due-today-amount="dueTodayAmount()"
          :due-today-caption="dueTodayCaption()"
          :renewal-copy="renewalCopy()"
          checkout-provider-copy="You will finish payment on Lemon Squeezy. Card entry, tax, and receipts are handled there."
          :cta-label="checkoutButtonLabel()"
          cta-supporting-copy="No surprise charges. Manage or cancel any time from billing settings."
          :loading="checkoutPlanSlug === selectedPlan.slug"
          :cta-disabled="!periodCheckoutAvailable(selectedPlan, selectedPeriod)"
          @update:selectedCadence="selectedPeriod = $event as BillingPeriod"
          @continue="handleCheckout"
        >
          <template #footer>
            <p class="text-sm leading-7 text-tertiary">
              By continuing, you agree to automatic renewal until you cancel. Review our
              <RouterLink to="/refund" class="text-secondary transition-colors hover:text-primary">
                refund policy
              </RouterLink>
              and
              <a
                href="https://www.lemonsqueezy.com/buyer-terms"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center gap-1 text-secondary transition-colors hover:text-primary"
              >
                <span>Lemon Squeezy buyer terms</span>
                <ExternalLink :size="14" />
              </a>
              before checkout.
            </p>
          </template>
        </PaywallCheckoutPreview>
      </div>
    </div>
  </section>
</template>
