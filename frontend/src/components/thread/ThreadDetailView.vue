<script setup lang="ts">
/**
 * ThreadDetailView
 *
 * Main thread detail view with 4 tabs:
 * - Thread: Raw conversation with keyword highlighting
 * - Overview: Sentiment breakdown, top keywords, AI summary
 * - Keywords: Keyword bubble map with filtered comments
 * - Opportunities: Potential leads with buying signals
 */
import { ref, inject, computed } from 'vue'
import { ArrowLeft, Loader2, X } from 'lucide-vue-next'
import CanvasTabs from '@/components/ui/CanvasTabs.vue'
import PostHeader from './PostHeader.vue'
import CommentNode from './CommentNode.vue'
import ThreadOverviewTab from './ThreadOverviewTab.vue'
import ThreadKeywordsTab from './ThreadKeywordsTab.vue'
import type { ThreadDetail } from '@/types/thread'
import type { ThreadInsights } from '@/types/threadInsights'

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

// Tab configuration - 4 tabs
const tabs = [
  { id: 'thread', label: 'Thread' },
  { id: 'overview', label: 'Overview' },
  { id: 'keywords', label: 'Keywords' },
]
const activeTab = ref('thread')

// Mock insights data for Phase 1
const mockInsights = computed<ThreadInsights>(() => ({
  sentiment: {
    positive: 12,
    neutral: 8,
    negative: 5,
  },
  keywords: [
    { id: '1', word: 'integration', count: 8, relevance: 95, category: 'feature', trend: 'up' },
    { id: '2', word: 'pricing', count: 6, relevance: 88, category: 'pain', trend: 'up' },
    { id: '3', word: 'API', count: 5, relevance: 82, category: 'feature', trend: 'stable' },
    { id: '4', word: 'competitor', count: 4, relevance: 75, category: 'competitor', trend: 'up' },
    { id: '5', word: 'automation', count: 4, relevance: 72, category: 'feature', trend: 'up' },
    { id: '6', word: 'slow', count: 3, relevance: 68, category: 'pain', trend: 'down' },
    { id: '7', word: 'dashboard', count: 3, relevance: 65, category: 'feature', trend: 'stable' },
    { id: '8', word: 'startup', count: 2, relevance: 55, category: 'general', trend: 'stable' },
  ],
  aiSummary:
    'This thread discusses challenges with current automation and integration solutions. Key themes include pricing concerns among startups, requests for better API documentation, and comparisons with competitor offerings. Several users expressed interest in dashboard improvements and faster response times. Overall sentiment leans positive with specific pain points around onboarding complexity.',
  leads: [
    {
      id: '1',
      author: 'startup_founder',
      commentId: 'c1',
      commentSnippet:
        "We're actively looking for a solution that handles our automation needs. Budget is $500/mo if it works well.",
      painPoint: 'Needs affordable automation for their growing SaaS startup',
      signalStrength: 9,
    },
    {
      id: '2',
      author: 'techie_pm',
      commentId: 'c2',
      commentSnippet:
        'Our current tool is too slow for our workflow. Would love to try something better if you have a trial.',
      painPoint: 'Frustrated with slow performance of current solution',
      signalStrength: 7,
    },
    {
      id: '3',
      author: 'dev_ops_sarah',
      commentId: 'c3',
      commentSnippet:
        'Interesting approach. We might consider this for our next project if the API is solid.',
      painPoint: 'Looking for better API integration options',
      signalStrength: 5,
    },
    {
      id: '4',
      author: 'curious_user',
      commentId: 'c4',
      commentSnippet: 'Cool idea. Not sure if we need it but bookmarking for later.',
      painPoint: 'General interest, no immediate need',
      signalStrength: 2,
    },
  ],
}))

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

      <!-- Overview Tab Content -->
      <div v-else-if="thread && activeTab === 'overview'" class="px-5 py-5">
        <ThreadOverviewTab
          :sentiment="mockInsights.sentiment"
          :keywords="mockInsights.keywords"
          :ai-summary="mockInsights.aiSummary"
          :comment-count="commentCount"
        />
      </div>

      <!-- Keywords Tab Content -->
      <div v-else-if="thread && activeTab === 'keywords'" class="px-5 py-5">
        <ThreadKeywordsTab
          :keywords="mockInsights.keywords"
          :comments="thread.comments"
          :source="thread.source"
        />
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

/* Canvas-style mono font for header */
.canvas-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  letter-spacing: -0.01em;
}
</style>
