<script setup lang="ts">
const model = defineModel<boolean>({ required: true })

defineProps<{
  disabled?: boolean
}>()
</script>

<template>
  <button
    type="button"
    role="switch"
    :aria-checked="model"
    :disabled="disabled"
    class="relative inline-flex h-7 w-12 items-center rounded-full border transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-info/30 disabled:opacity-50 disabled:cursor-not-allowed"
    :class="model ? 'border-info-muted bg-info-900/35' : 'bg-surface-inset border-secondary'"
    @click="model = !model"
  >
    <span
      class="inline-block h-5 w-5 transform rounded-full transition-transform duration-200"
      :class="model ? 'translate-x-6 bg-[var(--surface-cta)]' : 'translate-x-1 bg-strata-650'"
    />
  </button>
</template>
