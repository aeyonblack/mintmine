<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { Crown, ExternalLink, Sparkles, TriangleAlert, Zap, Check } from 'lucide-vue-next'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useToast } from '@/composables/useToast'
import { useBillingStore } from '@/stores/billing'
import type { BillingInvoice, BillingPlan } from '@/types/billing'
import { isApiError } from '@/types/api'
import { buildUpgradePath } from '@/utils/billingAccess'
import { useRoute } from 'vue-router'

type BillingAction =
  | {
      kind: 'link'
      label: string
      to: string
    }
  | {
      kind: 'portal'
      label: string
    }
  | null

const route = useRoute()
const billingStore = useBillingStore()
const { error: showErrorToast } = useToast()

const summary = computed(() => billingStore.summary)
const currentPlan = computed(() => billingStore.currentPlan)
const invoices = computed(() => billingStore.invoices)
const status = computed(() => String(summary.value?.subscription_status ?? 'none').toLowerCase())
const availablePlans = computed(() =>
  [...billingStore.availablePlans].sort((left, right) => left.price_cents - right.price_cents),
)

const suggestedPlan = computed<BillingPlan | null>(() => {
  if (status.value === 'active' && currentPlan.value?.slug === 'builder') {
    return availablePlans.value.find((plan) => plan.slug === 'pro') ?? currentPlan.value
  }
  if (currentPlan.value) return currentPlan.value
  return availablePlans.value.find((plan) => plan.slug === 'builder') ?? availablePlans.value[0] ?? null
})

const summaryPlan = computed<BillingPlan | null>(() => currentPlan.value ?? suggestedPlan.value)

const heading = computed(() => {
  if (currentPlan.value) return `${currentPlan.value.display_name} plan`
  if (status.value === 'past_due') return 'Billing needs attention'
  if (status.value === 'expired' || status.value === 'cancelled') return 'Plan access ended'
  return 'No active plan'
})

const subheading = computed(() => {
  if (status.value === 'active' && currentPlan.value?.slug === 'pro') {
    return 'Your highest-tier access is active. Manage renewal, payment details, and receipts from here.'
  }
  if (status.value === 'active' && currentPlan.value?.slug === 'builder') {
    return 'Builder is active. Upgrade when you need more room for search, alerts, and saved history.'
  }
  if (status.value === 'past_due') {
    return 'The workspace stays visible, but paid actions unlock again only after billing is restored or a new plan is selected.'
  }
  if (status.value === 'expired') {
    return 'Your previous access has expired. Choose a plan to unlock search, alerts, and history again.'
  }
  if (status.value === 'cancelled') {
    return 'Your subscription has been cancelled. You can restart access at any time from the plans page.'
  }
  return 'Choose a plan when you are ready to unlock paid actions across the workspace.'
})

const summaryIcon = computed(() => {
  if (status.value === 'past_due') return TriangleAlert
  if (currentPlan.value?.slug === 'pro') return Crown
  if (currentPlan.value?.slug === 'builder') return Zap
  return Sparkles
})

const primaryAction = computed<BillingAction>(() => {
  if (
    summary.value?.customer_portal_available &&
    (status.value === 'active' && currentPlan.value?.slug === 'pro')
  ) {
    return { kind: 'portal', label: 'Manage billing' }
  }

  if (summary.value?.customer_portal_available && status.value === 'past_due') {
    return { kind: 'portal', label: 'Fix billing' }
  }

  const planSlug =
    status.value === 'active' && currentPlan.value?.slug === 'builder'
      ? 'pro'
      : suggestedPlan.value?.slug ?? 'builder'

  return {
    kind: 'link',
    label: status.value === 'active' && currentPlan.value?.slug === 'builder' ? 'Upgrade plan' : 'View plans',
    to: buildUpgradePath({
      nextPath: route.fullPath,
      plan: planSlug,
    }),
  }
})

const secondaryAction = computed<BillingAction>(() => {
  if (!summary.value?.customer_portal_available) return null
  if (!currentPlan.value) return null
  if (primaryAction.value?.kind === 'portal') return null
  if (status.value !== 'active' && status.value !== 'cancelled') return null
  return { kind: 'portal', label: 'Manage billing' }
})

const detailLine = computed(() => {
  if (summary.value?.trial_eligible && !currentPlan.value) {
    return '3-day free trial available on your first checkout.'
  }
  if (status.value === 'active' && currentPlan.value?.billing_interval === 'year') {
    return summary.value?.current_period_end
      ? `Yearly billing active. Renews on ${formatDate(summary.value.current_period_end)}.`
      : 'Yearly billing is active.'
  }
  if (status.value === 'active' && summary.value?.current_period_end) {
    return `Renews on ${formatDate(summary.value.current_period_end)}.`
  }
  if (status.value === 'cancelled' && summary.value?.current_period_end) {
    return `Access ends on ${formatDate(summary.value.current_period_end)}.`
  }
  if (status.value === 'expired' && summary.value?.ended_at) {
    return `Access ended on ${formatDate(summary.value.ended_at)}.`
  }
  return 'Cancel anytime. Receipts and invoice links stay available here.'
})

const featureList = computed(() => {
  const plan = summaryPlan.value
  if (!plan) {
    return [
      'Start a plan to unlock search, alerts, and saved history.',
      'Compare Builder and Pro before checkout.',
    ]
  }

  const features = [
    `${plan.limits.search_units_per_period.toLocaleString()} search units each ${plan.billing_interval}`,
    `${plan.limits.active_alerts.toLocaleString()} active alerts`,
    `${plan.limits.alert_runs_per_period.toLocaleString()} alert runs each ${plan.billing_interval}`,
    `${plan.limits.history_retention_days} days of saved history`,
  ]

  features.push(
    plan.features.realtime_alerts ? 'Realtime alert delivery included' : 'Scheduled alert delivery included',
  )

  if (plan.sources.length > 0) {
    features.push(`${toSentence(plan.sources)} sources`)
  }

  return features.slice(0, 6)
})

function toSentence(items: string[]): string {
  if (items.length === 1) return items[0]
  if (items.length === 2) return `${items[0]} and ${items[1]}`
  return `${items.slice(0, -1).join(', ')}, and ${items[items.length - 1]}`
}

function formatCurrency(amountCents: number, currency = 'USD'): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    minimumFractionDigits: 2,
  }).format(amountCents / 100)
}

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

function formatStatusLabel(value: string): string {
  return value.replace(/_/g, ' ')
}

function statusClass(value: string): string {
  const normalized = value.toLowerCase()
  if (normalized === 'paid') return 'text-primary'
  if (normalized === 'pending' || normalized === 'open') return 'text-warning'
  if (normalized === 'refunded') return 'text-secondary'
  return 'text-error'
}

function invoiceStatusCopy(invoice: BillingInvoice): string {
  return formatStatusLabel(invoice.status)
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

onMounted(async () => {
  const tasks: Promise<unknown>[] = []

  if (!billingStore.summary) {
    tasks.push(
      billingStore.refreshSummary().catch((error) => {
        const message =
          error instanceof Error ? error.message : 'Unable to load your billing summary.'
        showErrorToast('Billing unavailable', message)
      }),
    )
  }

  if (billingStore.invoices.length === 0) {
    tasks.push(
      billingStore.refreshInvoices().catch((error) => {
        const message =
          error instanceof Error ? error.message : 'Unable to load your billing history.'
        showErrorToast('Invoices unavailable', message)
      }),
    )
  }

  await Promise.all(tasks)
})
</script>

<template>
  <div class="space-y-10 text-primary">
    <section class="space-y-8 border-b border-strata-900 pb-10">
      <div v-if="billingStore.summaryLoading && !summary" class="space-y-8">
        <div class="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
          <div class="flex gap-5">
            <div class="h-14 w-14 rounded shimmer" />
            <div class="space-y-3">
              <div class="h-10 w-64 max-w-full rounded shimmer" />
              <div class="h-6 w-[34rem] max-w-full rounded shimmer" />
            </div>
          </div>
          <div class="h-12 w-36 rounded-full shimmer" />
        </div>
        <div class="grid gap-3 sm:grid-cols-2">
          <div v-for="index in 6" :key="index" class="h-7 rounded shimmer" />
        </div>
      </div>

      <template v-else>
        <div class="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
          <div class="flex gap-5">
            <div class="flex h-14 w-14 shrink-0 items-start justify-center pt-1 text-primary">
              <component :is="summaryIcon" :size="40" :stroke-width="1.6" />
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

          <div class="flex shrink-0 flex-col items-start gap-3 lg:items-end">
            <RouterLink
              v-if="primaryAction?.kind === 'link'"
              :to="primaryAction.to"
              class="inline-flex items-center rounded-2xl bg-[var(--action-primary-bg)] px-5 py-3 text-sm font-semibold text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)]"
            >
              {{ primaryAction.label }}
            </RouterLink>

            <button
              v-else-if="primaryAction?.kind === 'portal'"
              type="button"
              class="inline-flex items-center rounded-2xl bg-[var(--action-primary-bg)] px-5 py-3 text-sm font-semibold text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)] disabled:cursor-not-allowed disabled:opacity-60"
              :disabled="billingStore.portalLoading"
              @click="handlePortal"
            >
              {{ primaryAction.label }}
            </button>

            <button
              v-if="secondaryAction?.kind === 'portal'"
              type="button"
              class="inline-flex items-center gap-2 text-sm font-medium text-secondary transition-colors hover:text-primary disabled:cursor-not-allowed disabled:opacity-60"
              :disabled="billingStore.portalLoading"
              @click="handlePortal"
            >
              <span>{{ secondaryAction.label }}</span>
              <ExternalLink :size="14" />
            </button>
          </div>
        </div>

        <ul class="grid gap-x-8 gap-y-3 pt-1 sm:grid-cols-2">
          <li
            v-for="feature in featureList"
            :key="feature"
            class="flex items-start gap-3 text-[15px] leading-7 text-secondary"
          >
            <Check :size="16" class="mt-1 shrink-0 text-secondary" />
            <span>{{ feature }}</span>
          </li>
        </ul>
      </template>
    </section>

    <section class="space-y-6">
      <SettingsSectionHeader
        title="Payment history"
        description="Receipts and invoice links synced into MintMine billing records."
      />

      <div v-if="billingStore.invoicesLoading && invoices.length === 0" class="space-y-4">
        <div class="hidden rounded-3xl border border-strata-800 bg-surface md:block">
          <div class="grid grid-cols-[1.1fr_1fr_1fr_0.9fr_0.55fr] gap-4 px-6 py-4">
            <div v-for="index in 5" :key="index" class="h-5 rounded shimmer" />
          </div>
          <div
            v-for="row in 4"
            :key="row"
            class="grid grid-cols-[1.1fr_1fr_1fr_0.9fr_0.55fr] gap-4 border-t border-strata-800 px-6 py-5"
          >
            <div v-for="index in 5" :key="index" class="h-6 rounded shimmer" />
          </div>
        </div>

        <div class="space-y-3 md:hidden">
          <div v-for="row in 3" :key="row" class="rounded-3xl border border-strata-800 bg-surface p-5">
            <div class="space-y-3">
              <div class="h-6 w-40 rounded shimmer" />
              <div class="h-5 w-28 rounded shimmer" />
              <div class="h-5 w-32 rounded shimmer" />
            </div>
          </div>
        </div>
      </div>

      <div
        v-else-if="invoices.length === 0"
        class="space-y-2 border-t border-strata-900 pt-6"
      >
        <p class="text-base font-medium text-primary">No payments yet</p>
        <p class="text-sm leading-6 text-secondary">
          Once a subscription starts, receipts and invoice links will appear here.
        </p>
      </div>

      <div v-else class="space-y-4">
        <div class="hidden rounded-3xl border border-strata-800 bg-surface md:block">
          <div
            class="grid grid-cols-[1.1fr_1fr_1fr_0.9fr_0.55fr] gap-4 px-6 py-4 text-sm font-medium text-tertiary"
          >
            <p>Date</p>
            <p>Due</p>
            <p>Total</p>
            <p>Status</p>
            <p>Actions</p>
          </div>

          <article
            v-for="invoice in invoices"
            :key="invoice.id"
            class="grid grid-cols-[1.1fr_1fr_1fr_0.9fr_0.55fr] gap-4 border-t border-strata-800 px-6 py-5"
          >
            <p class="text-base text-primary">{{ formatDate(invoice.created_at) }}</p>
            <p class="text-base text-secondary">{{ formatDate(invoice.due_at) }}</p>
            <p class="text-base text-primary">
              {{ formatCurrency(invoice.total_cents, invoice.currency.toUpperCase()) }}
            </p>
            <p class="text-base capitalize" :class="statusClass(invoice.status)">
              {{ invoiceStatusCopy(invoice) }}
            </p>
            <a
              v-if="invoice.invoice_url"
              :href="invoice.invoice_url"
              target="_blank"
              rel="noopener noreferrer"
              class="text-base text-primary underline underline-offset-4 transition-colors hover:text-secondary"
            >
              View
            </a>
            <span v-else class="text-base text-tertiary">-</span>
          </article>
        </div>

        <div class="space-y-3 md:hidden">
          <article
            v-for="invoice in invoices"
            :key="invoice.id"
            class="space-y-4 rounded-3xl border border-strata-800 bg-surface p-5"
          >
            <div class="flex items-start justify-between gap-4">
              <div class="space-y-1">
                <p class="text-sm text-tertiary">Created</p>
                <p class="text-base font-medium text-primary">{{ formatDate(invoice.created_at) }}</p>
              </div>
              <a
                v-if="invoice.invoice_url"
                :href="invoice.invoice_url"
                target="_blank"
                rel="noopener noreferrer"
                class="text-sm text-primary underline underline-offset-4"
              >
                View
              </a>
            </div>

            <div class="grid grid-cols-2 gap-4 text-sm">
              <div class="space-y-1">
                <p class="text-tertiary">Due</p>
                <p class="text-secondary">{{ formatDate(invoice.due_at) }}</p>
              </div>
              <div class="space-y-1">
                <p class="text-tertiary">Total</p>
                <p class="text-primary">
                  {{ formatCurrency(invoice.total_cents, invoice.currency.toUpperCase()) }}
                </p>
              </div>
              <div class="space-y-1">
                <p class="text-tertiary">Status</p>
                <p class="capitalize" :class="statusClass(invoice.status)">
                  {{ invoiceStatusCopy(invoice) }}
                </p>
              </div>
            </div>
          </article>
        </div>
      </div>
    </section>
  </div>
</template>
