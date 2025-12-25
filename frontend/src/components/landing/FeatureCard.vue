<script setup lang="ts">
import type { Component } from 'vue'

defineProps<{
  icon: Component
  title: string
  description: string
  highlight?: string
}>()
</script>

<template>
  <div
    class="p-6 sm:p-8 rounded-2xl bg-strata-900/80 border border-strata-800 hover:border-mint/30 transition-all duration-300 group hover:shadow-lg hover:shadow-mint/5"
  >
    <div
      class="w-12 h-12 bg-strata-800 rounded-xl flex items-center justify-center text-mint mb-5 group-hover:scale-110 group-hover:bg-strata-700 transition-all duration-300"
    >
      <component :is="icon" :size="24" />
    </div>
    <h3 class="text-white font-bold text-lg sm:text-xl mb-3">{{ title }}</h3>
    <p class="text-slate-400 text-sm sm:text-base leading-relaxed">
      <slot>{{ description }}</slot>
      <span v-if="highlight" class="text-mint font-mono text-xs sm:text-sm">
        {{ highlight }}
      </span>
    </p>
  </div>
</template>
