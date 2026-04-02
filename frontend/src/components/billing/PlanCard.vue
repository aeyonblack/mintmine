<script setup lang="ts">
import type { Component, PropType } from 'vue'
import { Check } from 'lucide-vue-next'
import PaywallCTA from '@/components/billing/PaywallCTA.vue'

const props = defineProps({
  icon: {
    type: Object as PropType<Component>,
    required: true,
  },
  name: {
    type: String,
    required: true,
  },
  subtitle: {
    type: String,
    required: true,
  },
  price: {
    type: String,
    required: true,
  },
  cadenceLabel: {
    type: String,
    required: true,
  },
  billingNote: {
    type: String,
    required: true,
  },
  featureIntro: {
    type: String,
    required: true,
  },
  features: {
    type: Array as PropType<string[]>,
    required: true,
  },
  ctaLabel: {
    type: String,
    required: true,
  },
  ctaSupportingCopy: {
    type: String,
    default: null,
  },
  highlighted: {
    type: Boolean,
    default: false,
  },
  badge: {
    type: String,
    default: null,
  },
  current: {
    type: Boolean,
    default: false,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

defineEmits<{
  (event: 'cta'): void
}>()
</script>

<template>
  <article
    class="flex h-full flex-col overflow-hidden rounded-[32px] border border-strata-800 bg-surface transition-colors shadow-border-xs"
  >
    <div class="flex flex-1 flex-col gap-8 px-8 py-8 sm:px-10 sm:py-10">
      <div class="flex items-start justify-between gap-4">
        <div
          class="flex h-16 w-16 items-center justify-center rounded-[22px] border border-strata-700 bg-surface-inset"
        >
          <component :is="icon" :size="28" class="text-primary" />
        </div>
        <span
          v-if="badge"
          class="rounded-full px-3.5 py-1.5 text-sm font-medium"
          :class="
            highlighted
              ? 'border border-info-muted bg-info-900/20 text-info-100'
              : 'bg-surface-deep text-secondary'
          "
        >
          {{ badge }}
        </span>
        <span
          v-else-if="current"
          class="rounded-full bg-surface-deep px-3.5 py-1.5 text-sm font-medium text-secondary"
        >
          Current
        </span>
      </div>

      <div class="space-y-2">
        <h2 class="text-4xl font-semibold tracking-tight text-primary">{{ name }}</h2>
        <p class="max-w-md text-lg leading-8 text-secondary">{{ subtitle }}</p>
      </div>

      <div class="space-y-2">
        <div class="flex flex-wrap items-end gap-x-3 gap-y-2">
          <span class="text-5xl font-semibold tracking-tight text-primary sm:text-6xl">
            {{ price }}
          </span>
          <div class="pb-1 text-base leading-6 text-secondary">
            <p>{{ cadenceLabel }}</p>
            <p>{{ billingNote }}</p>
          </div>
        </div>
      </div>

      <div class="space-y-2">
        <PaywallCTA
          :label="ctaLabel"
          :supporting-copy="ctaSupportingCopy"
          :loading="loading"
          :disabled="disabled"
          variant="light"
          @click="$emit('cta')"
        />
      </div>
    </div>

    <div class="border-t border-strata-800 px-8 py-8 sm:px-10">
      <p class="mb-4 text-lg font-medium text-primary">{{ featureIntro }}</p>
      <ul class="space-y-3.5">
        <li v-for="feature in props.features" :key="feature" class="flex items-start gap-3">
          <Check :size="18" class="mt-1 shrink-0 text-secondary" />
          <span class="text-[17px] leading-8 text-secondary">{{ feature }}</span>
        </li>
      </ul>
    </div>
  </article>
</template>
