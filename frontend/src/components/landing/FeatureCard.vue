<script setup lang="ts">
import type { Component } from 'vue'

defineProps<{
  icon: Component
  title: string
  step?: number
  accentColor?: 'mint' | 'gold' | 'pain'
}>()
</script>

<template>
  <div
    class="relative p-6 sm:p-8 rounded-2xl bg-strata-900/80 border border-strata-800 hover:border-mint/30 transition-all duration-300 group hover:shadow-xl hover:shadow-mint/5 overflow-hidden"
  >
    <!-- Step Number Badge -->
    <div
      v-if="step"
      class="absolute top-4 right-4 w-8 h-8 rounded-full bg-strata-800 border border-strata-700 flex items-center justify-center text-xs font-bold text-slate-500 group-hover:text-mint group-hover:border-mint/30 transition-all"
    >
      {{ step }}
    </div>

    <!-- Glow effect on hover -->
    <div
      class="absolute -inset-px rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none"
      :class="{
        'bg-gradient-to-br from-mint/10 via-transparent to-transparent': accentColor === 'mint' || !accentColor,
        'bg-gradient-to-br from-gold/10 via-transparent to-transparent': accentColor === 'gold',
        'bg-gradient-to-br from-pain/10 via-transparent to-transparent': accentColor === 'pain',
      }"
    ></div>

    <!-- Icon -->
    <div
      class="relative w-14 h-14 rounded-xl flex items-center justify-center mb-5 transition-all duration-300 group-hover:scale-110"
      :class="{
        'bg-mint/10 text-mint group-hover:bg-mint/20': accentColor === 'mint' || !accentColor,
        'bg-gold/10 text-gold group-hover:bg-gold/20': accentColor === 'gold',
        'bg-pain/10 text-pain group-hover:bg-pain/20': accentColor === 'pain',
      }"
    >
      <component :is="icon" :size="26" />
    </div>

    <!-- Content -->
    <h3 class="relative text-white font-bold text-lg sm:text-xl mb-3">{{ title }}</h3>
    <p class="relative text-slate-400 text-sm sm:text-base leading-relaxed">
      <slot></slot>
    </p>
  </div>
</template>
