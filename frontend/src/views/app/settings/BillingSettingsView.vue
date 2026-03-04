<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const { info: showInfoToast } = useToast()
const visibleInvoicesCount = ref(6)

const visibleInvoices = computed(() => settingsStore.invoices.slice(0, visibleInvoicesCount.value))
const hasMore = computed(() => visibleInvoicesCount.value < settingsStore.invoices.length)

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

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-secondary flex items-center justify-between gap-4">
        <div>
          <h3 class="text-base font-medium text-primary">{{ settingsStore.plan?.name || 'MVP plan' }}</h3>
          <p class="text-sm text-secondary mt-0.5">
            {{ settingsStore.plan?.subtitle || '$39/mo Growth' }} •
            {{ settingsStore.plan?.priceLabel || 'Billed monthly' }}
          </p>
        </div>
        <button
          type="button"
          class="shrink-0 px-4 py-2 rounded-lg bg-white text-black text-sm font-semibold transition-colors hover:bg-gray-100"
          @click="handleUpgrade"
        >
          Upgrade plan
        </button>
      </div>

      <div class="p-5 lg:p-6">
        <p class="text-sm font-medium text-primary">Plan features</p>
        <ul class="mt-3 space-y-1.5 text-sm text-secondary">
          <li
            v-for="feature in settingsStore.plan?.features ?? []"
            :key="feature"
            class="flex items-start gap-2"
          >
            <span class="mt-[2px] text-info">✓</span>
            <span>{{ feature }}</span>
          </li>
        </ul>
      </div>
    </section>

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-secondary flex items-center justify-between gap-3">
        <h3 class="text-base font-medium text-primary">Invoices</h3>
        <p class="text-xs text-secondary">MVP preview data</p>
      </div>

      <div class="px-5 lg:px-6 py-4 overflow-x-auto">
        <table class="min-w-full text-sm">
          <thead>
            <tr class="text-xs uppercase tracking-wide text-tertiary border-b border-secondary">
              <th class="py-2.5 pr-4 text-left font-medium">Date</th>
              <th class="py-2.5 pr-4 text-left font-medium">Due</th>
              <th class="py-2.5 pr-4 text-left font-medium">Total</th>
              <th class="py-2.5 pr-4 text-left font-medium">Status</th>
              <th class="py-2.5 text-left font-medium">Receipt</th>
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
              <td class="py-3.5 pr-4 text-primary">{{ formatCurrency(invoice.total) }}</td>
              <td class="py-3.5 pr-4">
                <span
                  class="text-xs px-2 py-1 rounded-md capitalize"
                  :class="
                    invoice.status === 'paid'
                      ? 'text-info bg-info/10'
                      : invoice.status === 'due'
                        ? 'text-warning bg-warning/10'
                        : 'text-error bg-error/10'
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

        <div v-if="hasMore" class="pt-4 flex justify-center">
          <button
            class="px-3.5 py-2 rounded-lg border border-secondary text-sm text-primary hover:bg-surface-hover transition-colors"
            @click="loadMore"
          >
            Load more
          </button>
        </div>
      </div>
    </section>
  </div>
</template>
