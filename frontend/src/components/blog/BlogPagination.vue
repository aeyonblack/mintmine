<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { ChevronLeft, ChevronRight } from 'lucide-vue-next'

const props = defineProps<{
  currentPage: number
  totalPages: number
}>()

// Generate page numbers to display (show max 5 pages)
const visiblePages = computed(() => {
  const pages: number[] = []
  const maxVisible = 5
  let start = Math.max(1, props.currentPage - Math.floor(maxVisible / 2))
  const end = Math.min(props.totalPages, start + maxVisible - 1)

  if (end - start + 1 < maxVisible) {
    start = Math.max(1, end - maxVisible + 1)
  }

  for (let i = start; i <= end; i++) {
    pages.push(i)
  }

  return pages
})
</script>

<template>
  <nav class="flex items-center justify-center gap-2 mt-12" aria-label="Blog pagination">
    <!-- Previous -->
    <RouterLink
      v-if="currentPage > 1"
      :to="`/blog?page=${currentPage - 1}`"
      class="flex items-center gap-1 px-4 py-2 rounded-lg text-slate-400 hover:text-mint hover:bg-strata-800 transition-all"
    >
      <ChevronLeft :size="18" />
      <span class="hidden sm:inline">Previous</span>
    </RouterLink>
    <span v-else class="flex items-center gap-1 px-4 py-2 text-slate-600 cursor-not-allowed">
      <ChevronLeft :size="18" />
      <span class="hidden sm:inline">Previous</span>
    </span>

    <!-- Page numbers -->
    <div class="flex items-center gap-1">
      <template v-for="page in visiblePages" :key="page">
        <RouterLink
          :to="`/blog?page=${page}`"
          class="w-10 h-10 flex items-center justify-center rounded-lg transition-all text-sm font-medium"
          :class="
            page === currentPage
              ? 'bg-mint text-strata-950 font-bold'
              : 'text-slate-400 hover:text-white hover:bg-strata-800'
          "
        >
          {{ page }}
        </RouterLink>
      </template>
    </div>

    <!-- Next -->
    <RouterLink
      v-if="currentPage < totalPages"
      :to="`/blog?page=${currentPage + 1}`"
      class="flex items-center gap-1 px-4 py-2 rounded-lg text-slate-400 hover:text-mint hover:bg-strata-800 transition-all"
    >
      <span class="hidden sm:inline">Next</span>
      <ChevronRight :size="18" />
    </RouterLink>
    <span v-else class="flex items-center gap-1 px-4 py-2 text-slate-600 cursor-not-allowed">
      <span class="hidden sm:inline">Next</span>
      <ChevronRight :size="18" />
    </span>
  </nav>
</template>
