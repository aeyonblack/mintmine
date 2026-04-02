<script setup lang="ts">
import type { Component, PropType } from 'vue'

defineProps({
  icon: {
    type: Object as PropType<Component>,
    required: true,
  },
  label: {
    type: String,
    required: true,
  },
  description: {
    type: String,
    default: null,
  },
})
</script>

<template>
  <div
    class="inline-flex max-w-full items-center gap-2.5 rounded-full border border-strata-800 bg-surface-inset px-4 py-2.5 text-sm text-secondary"
  >
    <component :is="icon" :size="15" class="shrink-0 text-primary" />
    <span class="truncate">{{ label }}</span>
    <span v-if="description" class="hidden text-tertiary lg:inline">{{ description }}</span>
  </div>
</template>
