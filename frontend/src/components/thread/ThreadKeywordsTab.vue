<script setup lang="ts">
/**
 * ThreadKeywordsTab - Keyword analysis for thread comments
 *
 * Shows keyword bubble map (reused from main canvas) and filtered comments.
 * Selecting a keyword filters comments to show only those containing it.
 * Selected keyword state persists across tab navigation via store.
 */
import { computed } from 'vue'
import { storeToRefs } from 'pinia'
import KeywordBubbleChart from '@/components/charts/KeywordBubbleChart.vue'
import ExpandableComment from './ExpandableComment.vue'
import { useThreadInsights } from '@/stores/threadInsights'
import type { ThreadKeyword } from '@/types/threadInsights'
import type { CommentNode, ThreadSource } from '@/types/thread'

const props = defineProps<{
  keywords: ThreadKeyword[]
  comments: readonly CommentNode[]
  source: ThreadSource
}>()

// Get selected keyword from store for persistence
const insightsStore = useThreadInsights()
const { selectedKeywordId } = storeToRefs(insightsStore)

// Handle keyword toggle from bubble chart
function handleKeywordToggled(keywordId: string, _keywordWord: string) {
  insightsStore.toggleKeyword(keywordId)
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

// Reset filter
function resetFilter() {
  insightsStore.setSelectedKeyword(null)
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
        <ExpandableComment
          v-for="comment in filteredComments"
          :key="comment.id"
          :comment="comment"
          :source="source"
          :highlighted-content="highlightKeyword(comment.content)"
        />
      </div>

      <!-- Empty State -->
      <div v-else class="text-center py-8">
        <p class="text-[13px] text-tertiary">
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
  font-size: 0.96em;
  letter-spacing: -0.01em;
}
</style>
