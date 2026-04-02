<script setup lang="ts">
import { LoaderCircle } from 'lucide-vue-next'

withDefaults(
  defineProps<{
    label: string
    supportingCopy?: string | null
    loading?: boolean
    disabled?: boolean
    variant?: 'light' | 'dark' | 'accent' | 'outline'
  }>(),
  {
    supportingCopy: null,
    loading: false,
    disabled: false,
    variant: 'light',
  },
)

defineEmits<{
  (event: 'click'): void
}>()
</script>

<template>
  <div class="space-y-3">
    <button
      type="button"
      class="inline-flex w-full items-center justify-center rounded-[18px] px-5 py-4 text-base font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-50"
      :class="
        variant === 'accent'
          ? 'border border-info-muted bg-info-900/25 text-primary hover:bg-info-900/35'
          : variant === 'dark'
            ? 'bg-surface-inset text-primary hover:bg-surface-hover'
            : variant === 'outline'
              ? 'border border-strata-800 bg-transparent text-primary hover:border-strata-700 hover:bg-surface-hover'
              : 'bg-[var(--action-primary-bg)] text-[var(--action-primary-text)] hover:bg-[var(--action-primary-bg-hover)]'
      "
      :disabled="disabled || loading"
      @click="$emit('click')"
    >
      <LoaderCircle v-if="loading" :size="18" class="animate-spin" />
      <span v-else>{{ label }}</span>
    </button>
    <p v-if="supportingCopy" class="text-center text-sm leading-6 text-tertiary">
      {{ supportingCopy }}
    </p>
  </div>
</template>
