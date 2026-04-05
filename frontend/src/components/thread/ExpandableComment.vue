<script setup lang="ts">
/**
 * ExpandableComment - Comment card with expand/collapse functionality
 *
 * Displays truncated comment content with ability to expand to full height.
 * Uses Vue transition for smooth vertical expansion animation.
 */
import { ref } from 'vue'
import { ChevronDown } from 'lucide-vue-next'
import AuthorAvatar from './AuthorAvatar.vue'
import type { CommentNode, ThreadSource } from '@/types/thread'

const props = defineProps<{
  comment: CommentNode
  source: ThreadSource
  highlightedContent: string
}>()

const isExpanded = ref(false)
const showExpandButton = ref(false)
const contentRef = ref<HTMLParagraphElement | null>(null)

// Check if content is truncated after mount
function checkTruncation(el: HTMLParagraphElement) {
  if (el) {
    contentRef.value = el
    // Check if scrollHeight > clientHeight means content is truncated
    showExpandButton.value = el.scrollHeight > el.clientHeight
  }
}

// Toggle expand/collapse
function toggleExpand() {
  isExpanded.value = !isExpanded.value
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
</script>

<template>
  <div class="bg-strata-800/30 rounded-lg p-3 border border-strata-700/30 transition-all">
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
    <div class="relative">
      <p
        ref="contentRef"
        :class="[
          'text-[13px] text-secondary leading-[1.65] transition-all duration-300 ease-in-out',
          { 'line-clamp-3': !isExpanded }
        ]"
        v-html="highlightedContent"
        @vue:mounted="(e) => checkTruncation(e.el as HTMLParagraphElement)"
      ></p>

      <!-- Expand/Collapse Button -->
      <button
        v-if="showExpandButton"
        @click="toggleExpand"
        class="mt-2 flex items-center gap-1 text-[10px] text-sky-400 hover:text-sky-300 font-medium transition-colors"
      >
        <span>{{ isExpanded ? 'Show less' : 'Show more' }}</span>
        <ChevronDown
          :size="12"
          :class="['transition-transform duration-300', { 'rotate-180': isExpanded }]"
        />
      </button>
    </div>
  </div>
</template>

<style scoped>
/* Smooth height transition for expanded content */
p {
  overflow: hidden;
}
</style>
