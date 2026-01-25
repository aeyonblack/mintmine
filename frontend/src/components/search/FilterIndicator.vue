<script setup lang="ts">
/**
 * FilterIndicator - Minimal, subtle filter status display
 * Shows active canvas filters with quiet, refined styling
 */
import { X } from 'lucide-vue-next'

export interface ActiveFilter {
  type: string
  label: string
}

const props = defineProps<{
  activeFilters: ActiveFilter[]
  totalResults: number
  filteredResults: number
}>()

const emit = defineEmits<{
  (e: 'clearFilter', type: string, label: string): void
  (e: 'clearAll'): void
}>()

function handleClearFilter(filter: ActiveFilter) {
  emit('clearFilter', filter.type, filter.label)
}

function handleClearAll() {
  emit('clearAll')
}
</script>

<template>
  <Transition
    enter-active-class="transition-all duration-300 ease-out"
    leave-active-class="transition-all duration-200 ease-in"
    enter-from-class="opacity-0 -translate-y-1"
    leave-to-class="opacity-0 -translate-y-1"
  >
    <div
      v-if="activeFilters.length > 0"
      class="sticky top-[140px] z-20 bg-base py-1 flex items-center justify-between gap-3 min-h-[28px]"
    >
      <!-- Filter pills -->
      <div class="flex items-center gap-1 flex-wrap">
        <button
          v-for="filter in activeFilters"
          :key="`${filter.type}-${filter.label}`"
          @click="handleClearFilter(filter)"
          class="inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded text-[10px] font-medium bg-strata-800/50 text-tertiary hover:text-secondary hover:bg-strata-800 transition-all group leading-none"
        >
          <span>{{ filter.label }}</span>
          <X :size="10" class="opacity-40 group-hover:opacity-70 transition-opacity" />
        </button>
      </div>

      <!-- Results count and clear -->
      <div class="flex items-center gap-2 text-[10px] leading-none whitespace-nowrap">
        <span class="text-tertiary/70">
          {{ filteredResults }} of {{ totalResults }}
        </span>

        <button
          @click="handleClearAll"
          class="text-tertiary hover:text-secondary transition-colors"
        >
          Clear
        </button>
      </div>
    </div>
  </Transition>
</template>
