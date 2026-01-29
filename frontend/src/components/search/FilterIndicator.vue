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
    enter-active-class="transition-opacity duration-200"
    leave-active-class="transition-opacity duration-150"
    enter-from-class="opacity-0"
    leave-to-class="opacity-0"
  >
    <div
      v-if="activeFilters.length > 0"
      class="bg-base pb-2 border-b border-strata-800 flex items-center justify-between gap-2"
    >
      <!-- Filter pills -->
      <div class="flex items-center gap-1 flex-wrap">
        <button
          v-for="filter in activeFilters"
          :key="`${filter.type}-${filter.label}`"
          @click="handleClearFilter(filter)"
          class="inline-flex items-center gap-0.5 px-1.5 py-[6px] rounded text-[10px] font-medium bg-strata-800/50 text-tertiary hover:text-secondary hover:bg-strata-800 transition-colors group leading-none"
        >
          <span class="leading-none">{{ filter.label }}</span>
          <X
            :size="16"
            class="opacity-40 group-hover:opacity-70 transition-opacity flex-shrink-0"
          />
        </button>
      </div>

      <!-- Results count and clear -->
      <div class="flex items-center gap-1 text-[10px] leading-none whitespace-nowrap flex-shrink-0">
        <span class="text-sm text-[#94a3b8] leading-none">Showing</span>
        <span class="text-sm leading-none"> {{ filteredResults }} of {{ totalResults }} </span>
      </div>
    </div>
  </Transition>
</template>
