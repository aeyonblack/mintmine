<script setup lang="ts">
import SearchResultItem from '@/components/search/SearchResultItem.vue'
import FilterIndicator from '@/components/search/FilterIndicator.vue'

export interface ActiveFilter {
  type: string
  label: string
}

const props = defineProps<{
  results: any[]
  hasSearched: boolean
  keywords: string[]
  activeFilters?: ActiveFilter[]
  totalResults?: number
}>()

const emit = defineEmits<{
  (e: 'save', id: string): void
  (e: 'clearFilter', type: string, label: string): void
  (e: 'clearAllFilters'): void
}>()
</script>

<template>
  <!-- Filter Indicator -->
  <FilterIndicator
    v-if="activeFilters && activeFilters.length > 0"
    :active-filters="activeFilters"
    :total-results="totalResults || 0"
    :filtered-results="results.length"
    @clear-filter="(type, label) => emit('clearFilter', type, label)"
    @clear-all="emit('clearAllFilters')"
  />

  <Transition
    enter-active-class="transition-all duration-700 ease-out"
    leave-active-class="transition-all duration-300 ease-out"
    enter-from-class="opacity-0 translate-y-8"
    leave-to-class="opacity-0 -translate-y-4"
  >
    <div v-if="props.results.length > 0" class="mt-6 space-y-4">
      <SearchResultItem
        v-for="result in props.results"
        :key="result.id"
        :result="result"
        :keywords="props.keywords"
        @save="(id: string) => emit('save', id)"
      />
    </div>
  </Transition>

  <!-- Empty State -->
  <Transition
    enter-active-class="transition-all duration-500 ease-out"
    leave-active-class="transition-all duration-300 ease-out"
    enter-from-class="opacity-0 scale-95"
    leave-to-class="opacity-0 scale-95"
  >
    <div v-if="props.hasSearched && props.results.length === 0" class="mt-20 text-center">
      <div
        class="w-16 h-16 mx-auto mb-4 rounded-full bg-elevated flex items-center justify-center"
      >
        <svg
          xmlns="http://www.w3.org/2000/svg"
          width="32"
          height="32"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          class="text-muted"
        >
          <circle cx="11" cy="11" r="8" />
          <path d="m21 21-4.35-4.35" />
        </svg>
      </div>
      <h3 class="text-xl font-medium text-primary mb-2">No results found</h3>
      <p class="text-tertiary">Try adjusting your search terms or filters</p>
    </div>
  </Transition>

  <!-- Initial State -->
  <Transition
    enter-active-class="transition-all duration-500 ease-out"
    leave-active-class="transition-all duration-300 ease-out"
    enter-from-class="opacity-0 scale-95"
    leave-to-class="opacity-0 scale-95"
  >
    <div v-if="!props.hasSearched && props.results.length === 0" class="mt-20 text-center">
      <div
        class="w-16 h-16 mx-auto mb-4 rounded-full bg-elevated flex items-center justify-center"
      >
        <svg
          xmlns="http://www.w3.org/2000/svg"
          width="32"
          height="32"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          class="text-brand"
        >
          <circle cx="11" cy="11" r="8" />
          <path d="m21 21-4.35-4.35" />
        </svg>
      </div>
      <h3 class="text-xl font-medium text-primary mb-2">Start your search</h3>
      <p class="text-tertiary">Discover insights from across multiple platforms</p>
    </div>
  </Transition>
</template>
