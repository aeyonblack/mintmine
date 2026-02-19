<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Check, CircleHelp } from 'lucide-vue-next'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const { info: showInfoToast } = useToast()

const visibleInvoicesCount = ref(6)

const visibleInvoices = computed(() => settingsStore.invoices.slice(0, visibleInvoicesCount.value))
const hasMore = computed(() => visibleInvoicesCount.value < settingsStore.invoices.length)
const latestInvoice = computed(() => settingsStore.invoices[0] ?? null)
const paidInvoiceCount = computed(
  () => settingsStore.invoices.filter((invoice) => invoice.status === 'paid').length,
)
const averageInvoiceTotal = computed(() => {
  if (settingsStore.invoices.length === 0) return 0
  const total = settingsStore.invoices.reduce((sum, invoice) => sum + invoice.total, 0)
  return total / settingsStore.invoices.length
})

function formatCurrency(value: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2,
  }).format(value)
}

function formatDate(value: string): string {
  return new Date(value).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

function loadMore() {
  visibleInvoicesCount.value += 6
}

function handleUpgrade() {
  showInfoToast('Coming soon', 'Plan upgrades will be available in the upcoming billing pass')
}

onMounted(() => {
  if (!settingsStore.plan || settingsStore.invoices.length === 0) {
    void settingsStore.refreshBilling()
  }
})
</script>

<template>
  <div class="space-y-6">
    <SettingsSectionHeader
      title="Billing"
      description="Review your current plan and invoice history."
    />

    <section class="rounded-xl border border-strata-800/60 bg-surface/50 p-5 lg:p-6 space-y-5">
      <div class="flex items-center justify-between gap-4">
        <div class="space-y-1">
          <p class="text-xs uppercase tracking-wide text-tertiary">Current plan</p>
          <h3 class="text-2xl font-semibold text-primary">{{ settingsStore.plan?.name || 'MVP plan' }}</h3>
        </div>
        <button
          class="px-4 py-2.5 rounded-lg bg-info text-primary text-sm font-semibold hover:bg-info-dark transition-colors"
          @click="handleUpgrade"
        >
          Upgrade plan
        </button>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,0.8fr)] gap-4 lg:gap-5">
        <div class="rounded-lg border border-strata-800/60 bg-container p-4">
          <p class="text-base font-medium text-primary">
            {{ settingsStore.plan?.subtitle || '$39/mo Growth' }}
          </p>
          <p class="mt-1 text-sm text-secondary">{{ settingsStore.plan?.priceLabel || 'Billed monthly' }}</p>

          <ul class="mt-4 grid grid-cols-1 xl:grid-cols-2 gap-x-5 gap-y-2">
            <li
              v-for="feature in settingsStore.plan?.features ?? []"
              :key="feature"
              class="text-sm text-secondary flex items-start gap-2"
            >
              <Check :size="14" class="text-info mt-[2px] shrink-0" />
              <span>{{ feature }}</span>
            </li>
          </ul>
        </div>

        <div class="rounded-lg border border-strata-800/60 bg-container p-4">
          <p class="text-xs uppercase tracking-wide text-tertiary">Billing snapshot</p>
          <div class="mt-3 space-y-2.5 text-sm">
            <div class="flex items-center justify-between gap-3">
              <span class="text-secondary">Latest invoice</span>
              <span class="text-primary font-medium">{{
                latestInvoice ? formatCurrency(latestInvoice.total) : '$0.00'
              }}</span>
            </div>
            <div class="flex items-center justify-between gap-3">
              <span class="text-secondary">Latest charge date</span>
              <span class="text-primary font-medium">{{
                latestInvoice ? formatDate(latestInvoice.date) : 'N/A'
              }}</span>
            </div>
            <div class="flex items-center justify-between gap-3">
              <span class="text-secondary">Invoices paid</span>
              <span class="text-primary font-medium">{{ paidInvoiceCount }}</span>
            </div>
            <div class="flex items-center justify-between gap-3">
              <span class="text-secondary">Average invoice</span>
              <span class="text-primary font-medium">{{ formatCurrency(averageInvoiceTotal) }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="rounded-xl border border-secondary bg-surface/50 p-5 lg:p-6">
      <div class="flex items-center justify-between gap-3 mb-4">
        <h3 class="text-xl font-semibold text-primary">Invoices</h3>
        <p class="text-xs text-tertiary">Mock data for MVP preview</p>
      </div>

      <div class="overflow-x-auto">
        <table class="min-w-full text-sm">
          <thead>
            <tr class="text-xs uppercase tracking-wide text-tertiary border-b border-secondary">
              <th class="py-2.5 pr-4 text-left font-medium">Date</th>
              <th class="py-2.5 pr-4 text-left font-medium">Due</th>
              <th class="py-2.5 pr-4 text-left font-medium">Total</th>
              <th class="py-2.5 pr-4 text-left font-medium">Status</th>
              <th class="py-2.5 text-left font-medium">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="invoice in visibleInvoices"
              :key="invoice.id"
              class="border-b border-secondary last:border-b-0"
            >
              <td class="py-3.5 pr-4 text-primary">{{ formatDate(invoice.date) }}</td>
              <td class="py-3.5 pr-4 text-secondary">{{ formatDate(invoice.dueDate) }}</td>
              <td class="py-3.5 pr-4 text-primary">
                <span class="inline-flex items-center gap-1.5">
                  {{ formatCurrency(invoice.total) }}
                  <CircleHelp :size="13" class="text-tertiary" />
                </span>
              </td>
              <td class="py-3.5 pr-4">
                <span
                  class="text-xs px-2 py-1 rounded-md border capitalize"
                  :class="
                    invoice.status === 'paid'
                      ? 'border-info/30 text-info bg-info/10'
                      : invoice.status === 'due'
                        ? 'border-warning/30 text-warning bg-warning/10'
                        : 'border-error/30 text-error bg-error/10'
                  "
                >
                  {{ invoice.status }}
                </span>
              </td>
              <td class="py-3.5">
                <a
                  :href="invoice.receiptUrl"
                  class="text-secondary underline underline-offset-4 hover:text-primary transition-colors"
                >
                  View
                </a>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="pt-5 flex justify-center">
        <button
          v-if="hasMore"
          class="px-4 py-2 rounded-lg border border-secondary text-sm text-primary hover:bg-surface-hover transition-colors"
          @click="loadMore"
        >
          Load more
        </button>
      </div>
    </section>
  </div>
</template>
