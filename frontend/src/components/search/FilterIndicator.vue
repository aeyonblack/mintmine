<script setup lang="ts">
/**
 * FilterIndicator - Shows active canvas filters on search results
 * Displays filter pills with clear actions for each filter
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
    enter-from-class="opacity-0 -translate-y-2"
    leave-to-class="opacity-0 -translate-y-2"
  >
    <div
      v-if="activeFilters.length > 0"
      class="mb-4 flex items-center gap-3 flex-wrap p-4 rounded-lg bg-elevated border border-strata-700"
    >
      <!-- Filter pills -->
      <div class="flex items-center gap-2 flex-wrap">
        <span class="text-sm font-medium text-secondary">Filtered by:</span>

        <button
          v-for="filter in activeFilters"
          :key="`${filter.type}-${filter.label}`"
          @click="handleClearFilter(filter)"
          class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-medium transition-all group"
          :class="{
            'bg-blue-500/10 text-blue-400 hover:bg-blue-500/20': filter.type === 'dateRange',
            'bg-green-500/10 text-green-400 hover:bg-green-500/20':
              filter.type === 'sentiment' && filter.label === 'Positive',
            'bg-slate-500/10 text-slate-400 hover:bg-slate-500/20':
              filter.type === 'sentiment' && filter.label === 'Neutral',
            'bg-red-500/10 text-red-400 hover:bg-red-500/20':
              filter.type === 'sentiment' && filter.label === 'Negative',
          }"
        >
          <span>{{ filter.label }}</span>
          <X :size="14" class="opacity-60 group-hover:opacity-100" />
        </button>
      </div>

      <!-- Results count -->
      <div class="flex items-center gap-3 ml-auto">
        <span class="text-xs text-tertiary">
          Showing {{ filteredResults }} of {{ totalResults }} results
        </span>

        <!-- Clear all button -->
        <button
          @click="handleClearAll"
          class="text-xs font-medium text-info hover:text-info/80 transition-colors"
        >
          Clear all
        </button>
      </div>
    </div>
  </Transition>
</template>
