<script setup lang="ts">
/**
 * ThreadDetailView
 *
 * Main thread detail view with tabs:
 * - Thread: Raw conversation with keyword highlighting
 * - Overview: Sentiment breakdown, top keywords, AI summary
 * - Keywords: Keyword bubble map with filtered comments
 */
import { ref, inject, computed, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { ArrowLeft, Loader2, X } from 'lucide-vue-next'
import CanvasTabs from '@/components/ui/CanvasTabs.vue'
import PostHeader from './PostHeader.vue'
import CommentNode from './CommentNode.vue'
import ThreadOverviewTab from './ThreadOverviewTab.vue'
import ThreadKeywordsTab from './ThreadKeywordsTab.vue'
import HeartbeatTypewriter from '@/components/ui/HeartbeatTypewriter.vue'
import { useThreadInsights } from '@/stores/threadInsights'
import type { ThreadDetail } from '@/types/thread'

const props = defineProps<{
  thread: ThreadDetail | null
  isLoading: boolean
  error: string | null
}>()

const emit = defineEmits<{
  (e: 'back'): void
  (e: 'retry'): void
  (e: 'close'): void
}>()

// Get keywords from parent for highlighting
const searchKeywords = inject<string[]>('searchKeywords', [])

// Tab configuration
const tabs = [
  { id: 'thread', label: 'Thread' },
  { id: 'overview', label: 'Overview' },
  { id: 'keywords', label: 'Topics' },
]
const activeTab = ref('thread')

// Thread insights store
const insightsStore = useThreadInsights()
const { insights, loading: insightsLoading, error: insightsError } = storeToRefs(insightsStore)

// Watch for thread changes and fetch insights
watch(
  () => props.thread,
  (newThread) => {
    if (newThread && !props.isLoading) {
      // Check if we need to fetch insights for this thread
      if (insightsStore.needsAnalysis(newThread.source, newThread.id)) {
        insightsStore.fetchInsights(newThread.source, newThread.id, 100, true)
      }
    }
  },
  { immediate: true },
)

// Comment count for AI summary threshold
const commentCount = computed(() => props.thread?.total_comments_loaded || 0)
</script>

<template>
  <div class="thread-detail-view flex flex-col h-full bg-strata-900">
    <!-- Header Bar -->
    <header class="border-b border-strata-800 px-4 py-3 flex items-center gap-3 flex-shrink-0">
      <!-- Back Button -->
      <button
        @click="emit('back')"
        class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-colors text-tertiary hover:text-primary flex-shrink-0"
        aria-label="Back to analysis"
      >
        <ArrowLeft :size="18" />
      </button>

      <!-- Title (truncated) -->
      <h2 class="text-sm font-medium text-primary truncate flex-1 min-w-0 canvas-font">
        {{ thread?.post.title || 'Loading...' }}
      </h2>

      <!-- Close Button -->
      <button
        @click="emit('close')"
        class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-colors text-tertiary hover:text-primary flex-shrink-0"
        aria-label="Close panel"
      >
        <X :size="18" />
      </button>
    </header>

    <!-- Tabs -->
    <div class="border-b border-strata-800 px-5 py-3 shrink-0">
      <CanvasTabs v-model="activeTab" :tabs="tabs" />
    </div>

    <!-- Content Area -->
    <div class="flex-1 overflow-y-auto scrollbar-thin">
      <!-- Loading State -->
      <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 gap-3">
        <HeartbeatTypewriter />
        <span class="text-xs text-tertiary mono-font">Loading thread...</span>
      </div>

      <!-- Error State -->
      <div
        v-else-if="error"
        class="flex flex-col items-center justify-center py-20 text-center px-6"
      >
        <div class="w-12 h-12 rounded-full bg-red-500/10 flex items-center justify-center mb-4">
          <X :size="20" class="text-red-400" />
        </div>
        <p class="text-sm text-secondary mb-4">{{ error }}</p>
        <button
          @click="emit('retry')"
          class="px-4 py-2 bg-strata-800 hover:bg-strata-700 rounded-lg text-xs font-medium transition-colors"
        >
          Try again
        </button>
      </div>

      <!-- Thread Tab Content -->
      <div v-else-if="thread && activeTab === 'thread'" class="px-5 py-5 forum-font">
        <!-- Post Section -->
        <PostHeader :post="thread.post" :source="thread.source" :keywords="searchKeywords" />

        <!-- Comments Section -->
        <section class="mt-6 pt-6 border-t border-strata-800">
          <!-- Comments Header -->
          <div class="flex items-center justify-between mb-5">
            <h3 class="text-xs font-semibold uppercase tracking-wide text-tertiary">
              {{ thread.total_comments_loaded }} Comments
            </h3>
          </div>

          <!-- Empty State -->
          <div
            v-if="thread.comments.length === 0"
            class="text-[15px] text-tertiary py-12 text-center"
          >
            No comments yet
          </div>

          <!-- Comments List -->
          <div v-else class="space-y-0">
            <CommentNode
              v-for="comment in thread.comments"
              :key="comment.id"
              :comment="comment"
              :max-depth="10"
              :keywords="searchKeywords"
              :source="thread.source"
            />
          </div>
        </section>
      </div>

      <!-- Overview Tab Content -->
      <div v-else-if="thread && activeTab === 'overview'" class="px-5 py-5">
        <!-- Loading State -->
        <div v-if="insightsLoading" class="flex flex-col items-center justify-center py-20 gap-3">
          <HeartbeatTypewriter />
          <span class="text-xs text-tertiary mono-font">Analyzing thread...</span>
        </div>

        <!-- Error State -->
        <div
          v-else-if="insightsError"
          class="flex flex-col items-center justify-center py-20 text-center px-6"
        >
          <div class="w-12 h-12 rounded-full bg-red-500/10 flex items-center justify-center mb-4">
            <X :size="20" class="text-red-400" />
          </div>
          <p class="text-[15px] text-secondary mb-2">Failed to load insights</p>
          <p class="text-[13px] text-tertiary">{{ insightsError }}</p>
        </div>

        <!-- Insights Content -->
        <ThreadOverviewTab
          v-else-if="insights"
          :sentiment="insights.sentiment"
          :keywords="insights.keywords"
          :ai-summary="insights.aiSummary"
          :comment-count="commentCount"
        />

        <!-- No Data State -->
        <div v-else class="text-center py-12">
          <p class="text-[15px] text-tertiary">No insights available</p>
        </div>
      </div>

      <!-- Keywords Tab Content -->
      <div v-else-if="thread && activeTab === 'keywords'" class="px-5 py-5">
        <!-- Loading State -->
        <div v-if="insightsLoading" class="flex flex-col items-center justify-center py-20 gap-3">
          <HeartbeatTypewriter />
          <span class="text-xs text-tertiary mono-font">Extracting keywords...</span>
        </div>

        <!-- Error State -->
        <div
          v-else-if="insightsError"
          class="flex flex-col items-center justify-center py-20 text-center px-6"
        >
          <div class="w-12 h-12 rounded-full bg-red-500/10 flex items-center justify-center mb-4">
            <X :size="20" class="text-red-400" />
          </div>
          <p class="text-[15px] text-secondary mb-2">Failed to load keywords</p>
          <p class="text-[13px] text-tertiary">{{ insightsError }}</p>
        </div>

        <!-- Keywords Content -->
        <ThreadKeywordsTab
          v-else-if="insights && insights.keywords.length > 0"
          :keywords="insights.keywords"
          :comments="thread.comments"
          :source="thread.source"
        />

        <!-- No Data State -->
        <div v-else class="text-center py-12">
          <p class="text-[15px] text-tertiary">No keywords found</p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Custom scrollbar for thread content */
.scrollbar-thin::-webkit-scrollbar {
  width: 6px;
}
.scrollbar-thin::-webkit-scrollbar-track {
  background: transparent;
}
.scrollbar-thin::-webkit-scrollbar-thumb {
  background: var(--color-strata-700);
  border-radius: 3px;
}
.scrollbar-thin::-webkit-scrollbar-thumb:hover {
  background: var(--color-strata-600);
}

/* Forum-style monospace font for thread content */
.forum-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  font-size: 0.96em;
  letter-spacing: -0.01em;
}

/* Canvas-style mono font for header */
.canvas-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  letter-spacing: -0.01em;
}

/* Mono font utility */
.mono-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  letter-spacing: -0.01em;
}
</style>
