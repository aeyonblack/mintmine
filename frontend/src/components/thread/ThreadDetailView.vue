<script setup lang="ts">
/**
 * ThreadDetailView
 *
 * Main thread detail view with clean forum-style design.
 * Uses shared CanvasTabs for consistency.
 */
import { ref, inject } from 'vue'
import { ArrowLeft, Loader2, X } from 'lucide-vue-next'
import CanvasTabs from '@/components/ui/CanvasTabs.vue'
import PostHeader from './PostHeader.vue'
import CommentNode from './CommentNode.vue'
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
  { id: 'insights', label: 'Insights' },
]
const activeTab = ref('thread')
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
      <h2 class="text-sm font-medium text-primary truncate flex-1 min-w-0">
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
    <div class="border-b border-strata-800 px-4 py-3 flex-shrink-0">
      <CanvasTabs v-model="activeTab" :tabs="tabs" />
    </div>

    <!-- Content Area -->
    <div class="flex-1 overflow-y-auto scrollbar-thin">
      <!-- Loading State -->
      <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 gap-3">
        <Loader2 :size="24" class="animate-spin text-mint" />
        <span class="text-xs text-tertiary">Loading thread...</span>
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
          <div v-if="thread.comments.length === 0" class="text-sm text-tertiary py-12 text-center">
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

      <!-- Insights Tab Content -->
      <div
        v-else-if="activeTab === 'insights'"
        class="flex flex-col items-center justify-center py-20 text-center px-6"
      >
        <div class="w-12 h-12 rounded-full bg-strata-800 flex items-center justify-center mb-4">
          <svg class="w-5 h-5 text-tertiary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
            />
          </svg>
        </div>
        <p class="text-sm text-secondary font-medium mb-1">Insights coming soon</p>
        <p class="text-xs text-tertiary">AI-powered analysis of this thread</p>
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
  font-size: 0.9em;
  letter-spacing: -0.01em;
}
</style>
