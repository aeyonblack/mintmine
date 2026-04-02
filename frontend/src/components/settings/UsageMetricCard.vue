<script setup lang="ts">
import { computed, type Component } from 'vue'

const props = withDefaults(
  defineProps<{
    title: string
    used: number
    limit: number
    remaining: number
    icon: Component
    bordered?: boolean
  }>(),
  {
    bordered: true,
  },
)

const progressPercent = computed(() => {
  if (props.limit <= 0) return 0
  return Math.min((props.used / props.limit) * 100, 100)
})

const statusLabel = computed(() => {
  if (props.limit <= 0) return 'Unavailable on the current plan'
  if (props.remaining <= 0) return 'Limit reached'
  if (progressPercent.value >= 85) return `${props.remaining.toLocaleString()} remaining`
  return `${props.remaining.toLocaleString()} remaining`
})

const progressToneClass = computed(() => {
  if (props.limit <= 0) return 'bg-strata-700'
  if (props.remaining <= 0) return 'bg-error'
  if (progressPercent.value >= 85) return 'bg-warning'
  return 'bg-info'
})

const rootClass = computed(() => {
  if (props.bordered) {
    return 'rounded-3xl border border-strata-800 bg-surface px-5 py-5'
  }
  return 'px-5 py-5 lg:px-6 lg:py-6'
})
</script>

<template>
  <article :class="rootClass">
    <div class="space-y-4">
      <div class="flex items-start justify-between gap-4">
        <div
          class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-strata-800 bg-surface-inset text-primary"
        >
          <component :is="icon" :size="18" />
        </div>

        <p class="text-sm font-medium text-secondary">
          {{ statusLabel }}
        </p>
      </div>

      <div class="space-y-1.5">
        <h3 class="text-base font-semibold text-primary">{{ title }}</h3>
        <p class="text-3xl font-semibold tracking-tight text-primary">
          {{ used.toLocaleString() }}
        </p>
        <p class="text-sm text-tertiary">
          Used
          <template v-if="limit > 0"> of {{ limit.toLocaleString() }}</template>
        </p>
      </div>

      <div class="space-y-2">
        <div class="h-2.5 overflow-hidden rounded-full bg-strata-800">
          <div
            class="h-full rounded-full transition-[width] duration-300 ease-out"
            :class="progressToneClass"
            :style="{ width: `${progressPercent}%` }"
          />
        </div>

        <div class="flex flex-wrap items-center justify-between gap-3 text-xs text-tertiary">
          <p>Remaining: {{ remaining.toLocaleString() }}</p>
          <p v-if="limit > 0">Limit: {{ limit.toLocaleString() }}</p>
        </div>
      </div>
    </div>
  </article>
</template>
