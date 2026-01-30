<script setup lang="ts">
/**
 * ThreadKeywordsTab - Keyword analysis for thread comments
 *
 * Shows keyword bubble map (reused from main canvas) and filtered comments.
 * Selecting a keyword filters comments to show only those containing it.
 */
import { ref, computed } from 'vue'
import KeywordBubbleChart from '@/components/charts/KeywordBubbleChart.vue'
import AuthorAvatar from './AuthorAvatar.vue'
import type { ThreadKeyword } from '@/types/threadInsights'
import type { CommentNode, ThreadSource } from '@/types/thread'

const props = defineProps<{
  keywords: ThreadKeyword[]
  comments: readonly CommentNode[]
  source: ThreadSource
}>()

// Selected keyword for filtering
const selectedKeywordId = ref<string | null>(null)

// Handle keyword toggle from bubble chart
function handleKeywordToggled(keywordId: string, _keywordWord: string) {
  if (selectedKeywordId.value === keywordId) {
    selectedKeywordId.value = null
  } else {
    selectedKeywordId.value = keywordId
  }
}

// Get selected keyword word for filtering
const selectedKeywordWord = computed(() => {
  if (!selectedKeywordId.value) return null
  const keyword = props.keywords.find((k) => k.id === selectedKeywordId.value)
  return keyword?.word || null
})

// Flatten comments for easier filtering
function flattenComments(comments: readonly CommentNode[]): CommentNode[] {
  const result: CommentNode[] = []
  for (const comment of comments) {
    result.push(comment)
    if (comment.children.length > 0) {
      result.push(...flattenComments(comment.children))
    }
  }
  return result
}

// Filtered comments based on selected keyword
const filteredComments = computed(() => {
  const allComments = flattenComments(props.comments)
  if (!selectedKeywordWord.value) return allComments

  const keyword = selectedKeywordWord.value.toLowerCase()
  return allComments.filter((c) => c.content.toLowerCase().includes(keyword))
})

// Highlight keyword in text
function highlightKeyword(text: string): string {
  if (!selectedKeywordWord.value) return text
  const keyword = selectedKeywordWord.value
  const regex = new RegExp(`(${keyword})`, 'gi')
  return text.replace(
    regex,
    '<mark class="bg-amber-500/30 text-amber-300 px-0.5 rounded">$1</mark>',
  )
}

// Format date
function formatDate(dateStr: string): string {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  if (days === 0) return 'Today'
  if (days === 1) return 'Yesterday'
  if (days < 7) return `${days}d ago`
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

// Reset filter
function resetFilter() {
  selectedKeywordId.value = null
}
</script>

<template>
  <div class="thread-keywords-tab space-y-6 forum-font">
    <!-- Keyword Bubble Chart -->
    <section>
      <KeywordBubbleChart
        :data="keywords"
        :selected-keywords="selectedKeywordId ? [selectedKeywordId] : []"
        @keyword-toggled="handleKeywordToggled"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700 to-transparent"></div>

    <!-- Filtered Comments Section -->
    <section>
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-xs font-semibold uppercase tracking-wide text-tertiary">
          {{ selectedKeywordWord ? `Comments with "${selectedKeywordWord}"` : 'All Comments' }}
          <span class="text-muted ml-1">({{ filteredComments.length }})</span>
        </h3>
        <button
          v-if="selectedKeywordWord"
          @click="resetFilter"
          class="text-[10px] text-amber-400 hover:text-amber-300 font-medium transition-colors"
        >
          Clear filter
        </button>
      </div>

      <!-- Comments List -->
      <div v-if="filteredComments.length > 0" class="space-y-3">
        <div
          v-for="comment in filteredComments"
          :key="comment.id"
          class="bg-strata-800/30 rounded-lg p-3 border border-strata-700/30"
        >
          <!-- Author Row -->
          <div class="flex items-center gap-2 mb-2">
            <AuthorAvatar :author="comment.author" size="sm" :source="source" />
            <span class="text-xs font-medium text-secondary">{{ comment.author }}</span>
            <span class="text-[10px] text-tertiary">·</span>
            <span class="text-[10px] text-tertiary">{{ formatDate(comment.created_at) }}</span>
            <span v-if="comment.score > 0" class="text-[10px] text-tertiary ml-auto">
              {{ comment.score }} pts
            </span>
          </div>

          <!-- Comment Content -->
          <p
            class="text-xs text-secondary leading-relaxed line-clamp-3"
            v-html="highlightKeyword(comment.content)"
          ></p>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="text-center py-8">
        <p class="text-xs text-tertiary">
          No comments
          <span v-if="selectedKeywordWord">containing "{{ selectedKeywordWord }}"</span>
        </p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.forum-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  font-size: 0.9em;
  letter-spacing: -0.01em;
}
</style>
