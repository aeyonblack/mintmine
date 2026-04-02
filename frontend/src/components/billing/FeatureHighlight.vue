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
    required: true,
  },
})
</script>

<template>
  <article class="space-y-4 border-t border-strata-900 pt-5">
    <div class="flex h-11 w-11 items-center justify-center rounded-full border border-strata-700 bg-strata-900/80">
      <component :is="icon" :size="18" class="text-brand" />
    </div>
    <div class="space-y-2">
      <h3 class="text-lg font-semibold tracking-tight text-primary">{{ label }}</h3>
      <p class="max-w-sm text-sm leading-6 text-secondary">{{ description }}</p>
    </div>
  </article>
</template>
