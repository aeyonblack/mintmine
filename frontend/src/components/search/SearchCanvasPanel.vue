<script setup lang="ts">
/**
 * SearchCanvasPanel
 *
 * Side panel for search analysis and thread detail.
 * Switches between Analysis tabs and Thread detail view.
 */
import { computed, provide } from 'vue'
import { X } from 'lucide-vue-next'
import CanvasTabs from '@/components/ui/CanvasTabs.vue'
import TrendsTab from '@/components/canvas/TrendsTab.vue'
import SourcesTab from '@/components/canvas/SourcesTab.vue'
import KeywordsTab from '@/components/canvas/KeywordsTab.vue'
import ThreadDetailView from '@/components/thread/ThreadDetailView.vue'
import type { ThreadDetail } from '@/types/thread'
import { DEFAULT_CANVAS_SPLIT_VW, DESKTOP_CANVAS_SPLIT_BREAKPOINT } from '@/utils/canvasLayout'

const props = withDefaults(
  defineProps<{
    open: boolean
    windowWidth: number
    canvasWidth: number
    splitStartVw?: number
    tabs: Array<{ id: string; label: string }>
    searchSources?: string[]
    searchSubreddits?: string[]
    searchKeywords?: string[]
    // Thread detail props
    threadDetail?: ThreadDetail | null
    isThreadViewActive?: boolean
    isThreadLoading?: boolean
    threadError?: string | null
  }>(),
  {
    splitStartVw: DEFAULT_CANVAS_SPLIT_VW,
  },
)

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'threadBack'): void
  (e: 'threadRetry'): void
}>()

const activeTab = defineModel<string>('activeTab', { required: true })

// Provide keywords for thread view highlighting
provide(
  'searchKeywords',
  computed(() => props.searchKeywords || []),
)
</script>

<template>
  <Teleport to="body">
    <!-- Desktop: Slide from right (≥ 1280px) -->
    <Transition
      enter-active-class="transition-all duration-500 ease-out"
      leave-active-class="transition-all duration-300 ease-out"
      enter-from-class="opacity-0 translate-x-8"
      leave-to-class="opacity-0 translate-x-8"
    >
      <div
        v-if="props.open && props.windowWidth >= DESKTOP_CANVAS_SPLIT_BREAKPOINT"
        class="fixed top-0 h-screen transition-all duration-500 ease-out z-50 p-3"
        :style="{ left: `${props.splitStartVw}vw`, width: `${props.canvasWidth}vw` }"
      >
        <div
          class="bg-strata-900 rounded-3xl shadow-[0_24px_52px_-38px_rgba(0,0,0,0.52)] h-full flex flex-col border border-strata-800 overflow-hidden"
        >
          <!-- Thread Detail View (when active) -->
          <ThreadDetailView
            v-if="props.isThreadViewActive"
            :thread="props.threadDetail ?? null"
            :is-loading="props.isThreadLoading ?? false"
            :error="props.threadError ?? null"
            @back="emit('threadBack')"
            @retry="emit('threadRetry')"
            @close="emit('close')"
          />

          <!-- Analysis View (default) -->
          <template v-else>
            <!-- Canvas Header -->
            <header
              class="border-b border-strata-800 px-5 py-4 flex items-center justify-between flex-shrink-0"
            >
              <h2 class="text-sm font-semibold text-primary canvas-font">Analysis</h2>
              <button
                @click="emit('close')"
                class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-colors text-tertiary hover:text-primary"
                aria-label="Close canvas"
              >
                <X :size="18" />
              </button>
            </header>

            <!-- Tabs -->
            <div class="border-b border-strata-800 px-5 py-3 shrink-0">
              <CanvasTabs v-model="activeTab" :tabs="props.tabs" />
            </div>

            <!-- Tab Content -->
            <div class="overflow-y-auto flex-1 scrollbar-thin">
              <div class="px-5 py-5 canvas-font">
                <TrendsTab v-if="activeTab === 'trends'" />
                <SourcesTab
                  v-else-if="activeTab === 'sources'"
                  :search-sources="searchSources"
                  :search-subreddits="searchSubreddits"
                />
                <KeywordsTab v-else-if="activeTab === 'keywords'" />
              </div>
            </div>
          </template>
        </div>
      </div>
    </Transition>

    <!-- Mobile/Tablet: Full screen overlay (< 1280px) -->
    <Transition
      enter-active-class="transition-all duration-300 ease-out"
      leave-active-class="transition-all duration-300 ease-out"
      enter-from-class="opacity-0 translate-y-full"
      leave-to-class="opacity-0 translate-y-full"
    >
      <div
        v-if="props.open && props.windowWidth < DESKTOP_CANVAS_SPLIT_BREAKPOINT"
        class="fixed inset-0 z-50 bg-strata-900 flex flex-col"
      >
        <!-- Thread Detail View (when active) -->
        <ThreadDetailView
          v-if="props.isThreadViewActive"
          :thread="props.threadDetail ?? null"
          :is-loading="props.isThreadLoading ?? false"
          :error="props.threadError ?? null"
          @back="emit('threadBack')"
          @retry="emit('threadRetry')"
          @close="emit('close')"
        />

        <!-- Analysis View (default) -->
        <template v-else>
          <!-- Canvas Header -->
          <header
            class="border-b border-strata-800 px-4 py-3 flex items-center justify-between flex-shrink-0 safe-top"
          >
            <h2 class="text-sm font-bold text-primary canvas-font">Analysis</h2>
            <button
              @click="emit('close')"
              class="w-10 h-10 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-colors text-tertiary hover:text-primary active:scale-95"
              aria-label="Close canvas"
            >
              <X :size="20" />
            </button>
          </header>

          <!-- Tabs -->
          <div class="border-b border-strata-800 px-4 py-3 flex-shrink-0">
            <CanvasTabs v-model="activeTab" :tabs="props.tabs" />
          </div>

          <!-- Tab Content -->
          <div class="overflow-y-auto flex-1 safe-bottom scrollbar-thin">
            <div class="px-4 py-5 canvas-font">
              <TrendsTab v-if="activeTab === 'trends'" />
              <SourcesTab
                v-else-if="activeTab === 'sources'"
                :search-sources="searchSources"
                :search-subreddits="searchSubreddits"
              />
              <KeywordsTab v-else-if="activeTab === 'keywords'" />
            </div>
          </div>
        </template>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.canvas-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  /* font-size: 0.9em; */
  letter-spacing: -0.01em;
}
</style>
