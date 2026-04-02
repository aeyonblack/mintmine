<script setup lang="ts">
interface PricingToggleOption {
  value: string
  label: string
  badge?: string | null
  disabled?: boolean
}

withDefaults(
  defineProps<{
    modelValue: string
    options: PricingToggleOption[]
    size?: 'sm' | 'md'
  }>(),
  {
    size: 'md',
  },
)

defineEmits<{
  (event: 'update:modelValue', value: string): void
}>()
</script>

<template>
  <div
    v-if="options.length > 1"
    class="inline-flex flex-wrap items-center gap-1 rounded-[22px] border border-strata-800 bg-surface-inset p-1.5"
  >
    <button
      v-for="option in options"
      :key="option.value"
      type="button"
      class="rounded-[16px] font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-45"
      :class="
        [
          size === 'sm' ? 'px-3 py-2 text-sm' : 'px-6 py-3 text-base',
          modelValue === option.value
            ? 'bg-surface-hover text-primary'
            : 'text-tertiary hover:text-secondary',
        ]
      "
      :disabled="option.disabled"
      @click="$emit('update:modelValue', option.value)"
    >
      <span>{{ option.label }}</span>
      <span v-if="option.badge" class="ml-2 text-sm text-info-300">
        {{ option.badge }}
      </span>
    </button>
  </div>
</template>
