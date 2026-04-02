<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowRight } from 'lucide-vue-next'
import { buildUpgradePath } from '@/utils/billingAccess'

const props = withDefaults(
  defineProps<{
    eyebrow?: string
    title: string
    description: string
    intent?: string
    plan?: string | null
    highlights?: string[]
    primaryLabel?: string
    secondaryLabel?: string
    secondaryTo?: string | null
  }>(),
  {
    eyebrow: 'Paid access',
    intent: null,
    plan: null,
    highlights: () => [],
    primaryLabel: 'See plans and pricing',
    secondaryLabel: 'Billing',
    secondaryTo: '/settings/billing',
  },
)

const route = useRoute()

const upgradePath = computed(() =>
  buildUpgradePath({
    nextPath: route.fullPath,
    reason: 'billing_required',
    intent: props.intent,
    plan: props.plan,
  }),
)
</script>

<template>
  <section class="space-y-6 border-y border-strata-900 py-8 lg:py-10">
    <div class="flex flex-col gap-8 xl:flex-row xl:items-end xl:justify-between">
      <div class="max-w-3xl space-y-4">
        <p class="text-[11px] uppercase tracking-[0.22em] text-tertiary">{{ eyebrow }}</p>
        <div class="space-y-3">
          <h1 class="text-3xl font-semibold tracking-tight text-primary sm:text-4xl">
            {{ title }}
          </h1>
          <p class="max-w-2xl text-base leading-7 text-secondary sm:text-lg">
            {{ description }}
          </p>
        </div>
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <RouterLink
          :to="upgradePath"
          class="inline-flex items-center gap-2 rounded-full bg-[var(--action-primary-bg)] px-5 py-2.5 text-sm font-semibold text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)]"
        >
          <span>{{ primaryLabel }}</span>
          <ArrowRight :size="14" />
        </RouterLink>
        <RouterLink
          v-if="secondaryTo"
          :to="secondaryTo"
          class="inline-flex items-center gap-2 rounded-full px-4 py-2.5 text-sm font-medium text-secondary transition-colors hover:text-primary"
        >
          <span>{{ secondaryLabel }}</span>
        </RouterLink>
      </div>
    </div>

    <div
      v-if="highlights.length > 0"
      class="grid gap-4 border-t border-strata-900 pt-5 sm:grid-cols-3"
    >
      <article v-for="highlight in highlights" :key="highlight" class="space-y-2">
        <span class="block h-px w-10 bg-strata-700/80" />
        <p class="text-sm leading-6 text-secondary">{{ highlight }}</p>
      </article>
    </div>
  </section>
</template>
