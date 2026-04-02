<script setup lang="ts">
import { Circle, CircleDot, CreditCard, Info } from 'lucide-vue-next'
import PaywallCTA from '@/components/billing/PaywallCTA.vue'

export interface PaywallCadenceOption {
  value: string
  label: string
  priceLabel: string
  note: string
  badge?: string | null
  disabled?: boolean
}

defineProps<{
  planName: string
  cadenceOptions: PaywallCadenceOption[]
  selectedCadence: string
  lineItemAmount: string
  subtotalAmount: string
  taxLabel: string
  dueTodayAmount: string
  dueTodayCaption?: string | null
  renewalCopy: string
  checkoutProviderCopy: string
  ctaLabel: string
  ctaSupportingCopy?: string | null
  loading?: boolean
  ctaDisabled?: boolean
}>()

defineEmits<{
  (event: 'update:selectedCadence', value: string): void
  (event: 'continue'): void
}>()
</script>

<template>
  <section class="mx-auto max-w-195 space-y-8 border-t border-strata-900 pt-12">
    <div class="space-y-2">
      <p class="text-sm uppercase tracking-[0.22em] text-tertiary">Review your order</p>
      <h2 class="text-4xl font-semibold tracking-tight text-primary sm:text-5xl">
        {{ planName }} plan
      </h2>
    </div>

    <div class="grid gap-4" :class="cadenceOptions.length > 1 ? 'md:grid-cols-2' : 'max-w-120'">
      <button
        v-for="option in cadenceOptions"
        :key="option.value"
        type="button"
        class="rounded-[26px] border px-6 py-6 text-left transition-colors disabled:cursor-not-allowed disabled:opacity-55"
        :class="
          selectedCadence === option.value && !option.disabled
            ? 'border-info-muted bg-info-900/20'
            : 'border-strata-800 bg-elevated hover:border-strata-700 hover:bg-surface-hover'
        "
        :disabled="option.disabled"
        @click="$emit('update:selectedCadence', option.value)"
      >
        <div class="flex items-start justify-between gap-4">
          <component
            :is="selectedCadence === option.value && !option.disabled ? CircleDot : Circle"
            :size="22"
            :class="
              selectedCadence === option.value && !option.disabled ? 'text-info-100' : 'text-secondary'
            "
          />
          <span
            v-if="option.badge"
            class="rounded-full bg-info-800/30 px-3 py-1 text-sm font-medium text-info-100"
          >
            {{ option.badge }}
          </span>
        </div>
        <div class="mt-8 space-y-1.5">
          <p class="text-3xl font-semibold tracking-tight text-primary">{{ option.label }}</p>
          <p class="text-xl text-secondary">{{ option.priceLabel }}</p>
          <p class="text-sm text-tertiary">{{ option.note }}</p>
          <p v-if="option.disabled" class="text-sm text-tertiary">Unavailable for checkout</p>
        </div>
      </button>
    </div>

    <div class="space-y-6">
      <div class="rounded-[28px] border border-strata-800 bg-surface-deep px-8 py-8">
        <div class="space-y-7">
          <h3 class="text-2xl font-semibold tracking-tight text-primary">Order details</h3>

          <div class="flex items-start justify-between gap-4 text-lg">
            <div>
              <p class="text-primary">{{ planName }}</p>
              <p class="text-secondary">
                {{ cadenceOptions.find((option) => option.value === selectedCadence)?.label }}
              </p>
            </div>
            <p class="text-primary">{{ lineItemAmount }}</p>
          </div>

          <div class="space-y-5 border-t border-strata-800 pt-6 text-lg">
            <div class="flex items-center justify-between gap-4">
              <p class="text-secondary">Subtotal</p>
              <p class="text-primary">{{ subtotalAmount }}</p>
            </div>
            <div class="flex items-center justify-between gap-4">
              <p class="text-secondary">Tax</p>
              <p class="text-primary">{{ taxLabel }}</p>
            </div>
          </div>

          <div class="border-t border-strata-800 pt-6">
            <div class="flex items-center justify-between gap-4 text-xl">
              <p class="font-medium text-primary">Total due today</p>
              <p class="font-medium text-primary">{{ dueTodayAmount }}</p>
            </div>
            <p v-if="dueTodayCaption" class="mt-3 max-w-2xl text-sm leading-6 text-secondary">
              {{ dueTodayCaption }}
            </p>
          </div>
        </div>
      </div>

      <div class="rounded-[28px] border border-strata-800 bg-surface-inset px-6 py-6">
        <div class="flex items-start gap-4">
          <Info :size="20" class="mt-0.5 shrink-0 text-secondary" />
          <p class="text-lg leading-8 text-secondary">{{ renewalCopy }}</p>
        </div>
      </div>

      <div class="rounded-[28px] border border-strata-800 bg-surface-inset px-6 py-6">
        <div class="flex items-start gap-4">
          <CreditCard :size="20" class="mt-0.5 shrink-0 text-secondary" />
          <div class="space-y-1.5">
            <p class="text-xl font-medium text-primary">Secure checkout</p>
            <p class="text-base leading-7 text-secondary">{{ checkoutProviderCopy }}</p>
          </div>
        </div>
      </div>

      <div class="space-y-4">
        <PaywallCTA
          :label="ctaLabel"
          :supporting-copy="ctaSupportingCopy"
          :loading="loading"
          :disabled="ctaDisabled"
          variant="light"
          @click="$emit('continue')"
        />
        <slot name="footer" />
      </div>
    </div>
  </section>
</template>
