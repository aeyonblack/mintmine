<script setup lang="ts">
/**
 * CanvasTabs
 *
 * Reusable tab component for canvas panels.
 * Ensures consistent tab styling across canvas and thread views.
 */
defineProps<{
  tabs: Array<{ id: string; label: string }>
  modelValue: string
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
}>()
</script>

<template>
  <div class="flex items-center justify-center gap-1 overflow-x-auto scrollbar-hide">
    <button
      v-for="tab in tabs"
      :key="tab.id"
      @click="emit('update:modelValue', tab.id)"
      class="relative px-3 py-2 text-[10px] font-semibold uppercase tracking-wider transition-all whitespace-nowrap rounded-lg"
      :class="
        modelValue === tab.id
          ? 'text-primary bg-strata-700/50'
          : 'text-tertiary hover:text-secondary hover:bg-strata-800/30'
      "
    >
      {{ tab.label }}
      <span
        v-if="modelValue === tab.id"
        class="absolute bottom-0 left-1/2 h-0.5 w-4 -translate-x-1/2 rounded-full bg-mint"
      />
    </button>
  </div>
</template>
