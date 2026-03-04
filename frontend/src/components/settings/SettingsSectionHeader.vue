<script setup lang="ts">
defineProps<{
  title: string
  description?: string
}>()
</script>

<template>
  <header class="space-y-2">
    <h2 class="text-xl lg:text-[1.5rem] font-semibold tracking-tight text-primary leading-tight">
      {{ title }}
    </h2>
    <p v-if="description" class="max-w-3xl text-sm lg:text-base text-secondary leading-relaxed">
      {{ description }}
    </p>
  </header>
</template>
