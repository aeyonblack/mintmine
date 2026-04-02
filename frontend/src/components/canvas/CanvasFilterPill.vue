<script setup lang="ts">
/**
 * CanvasFilterPill - Reusable filter status pill shown at bottom of canvas
 * Displays active filter count with reset functionality
 * Supports different content/text color themes per tab
 * 
 * Typography: All text uses text-xs (12px) for consistency across all tabs
 * Reset button: px-2.5 py-1 sizing
 */
import { computed } from 'vue'
import { RotateCcw } from 'lucide-vue-next'

type ColorTheme = 'neutral' | 'purple' | 'cyan' | 'amber'

const props = defineProps<{
  filterCount: number
  colorTheme?: ColorTheme
}>()

const emit = defineEmits<{
  (e: 'reset'): void
}>()

const theme = computed(() => props.colorTheme ?? 'neutral')

// Only text/content colors change per theme - no glowy backgrounds
const countClass = computed(() => {
  switch (theme.value) {
    case 'purple': return 'text-purple-400 font-semibold'
    case 'cyan': return 'text-cyan-400 font-semibold'
    case 'amber': return 'text-amber-400 font-semibold'
    default: return 'text-primary font-semibold'
  }
})

const buttonTextClass = computed(() => {
  switch (theme.value) {
    case 'purple': return 'text-purple-300 hover:text-purple-200'
    case 'cyan': return 'text-cyan-300 hover:text-cyan-200'
    case 'amber': return 'text-amber-300 hover:text-amber-200'
    default: return 'text-secondary hover:text-primary'
  }
})
</script>

<template>
  <Transition
    enter-active-class="transition-all duration-300 ease-out"
    leave-active-class="transition-all duration-200 ease-in"
    enter-from-class="opacity-0 translate-y-2"
    leave-to-class="opacity-0 translate-y-2"
  >
    <div
      v-if="filterCount > 0"
      class="fixed bottom-6 left-1/2 -translate-x-1/2 z-50"
    >
      <div class="flex items-center gap-3 px-4 py-2.5 rounded-full bg-strata-800/95 backdrop-blur-lg border border-strata-700 shadow-xl shadow-black/20">
        <div class="text-xs text-secondary">
          <span :class="countClass">{{ filterCount }}</span>
          {{ filterCount === 1 ? 'filter' : 'filters' }} active
        </div>
        <button
          @click="emit('reset')"
          class="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-strata-700 hover:bg-strata-600 hover:text-primary text-sm transition-all"
          :class="buttonTextClass"
        >
          <RotateCcw :size="12" />
          Reset
        </button>
      </div>
    </div>
  </Transition>
</template>
