<script setup lang="ts">
/**
 * CommentNode
 *
 * Recursive comment component with forum-style design.
 * Clean hierarchy with subtle threading lines.
 */
import { computed } from 'vue'
import AuthorAvatar from './AuthorAvatar.vue'
import type { CommentNode as CommentNodeType } from '@/types/thread'

const props = defineProps<{
  comment: CommentNodeType
  maxDepth?: number
  keywords?: string[]
  isFirst?: boolean
  source?: string // reddit, hackernews, producthunt
}>()

// Format relative time
const formattedDate = computed(() => {
  const date = new Date(props.comment.created_at)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))

  if (diffDays < 1) {
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
    if (diffHours < 1) {
      const diffMins = Math.floor(diffMs / (1000 * 60))
      return diffMins < 1 ? 'just now' : `${diffMins}m`
    }
    return `${diffHours}h`
  }
  if (diffDays < 7) return `${diffDays}d`
  if (diffDays < 30) return `${Math.floor(diffDays / 7)}w`
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
})

// Check if we should render children
const shouldRenderChildren = computed(() => {
  const maxDepth = props.maxDepth ?? 10
  return props.comment.children.length > 0 && props.comment.depth < maxDepth
})

// Highlight keywords in content
const highlightedContent = computed(() => {
  if (props.comment.is_deleted) return '[deleted]'

  let content = props.comment.content
  if (!props.keywords || props.keywords.length === 0) return content

  props.keywords.forEach((keyword) => {
    if (keyword.length < 2) return
    const regex = new RegExp(`(${keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi')
    content = content.replace(regex, '<mark class="keyword-highlight">$1</mark>')
  })

  return content
})

// Score display
const scoreDisplay = computed(() => {
  const score = props.comment.score
  if (score >= 1000) return `${(score / 1000).toFixed(1)}k`
  return score.toString()
})
</script>

<template>
  <article
    class="comment-node group"
    :class="[
      comment.depth === 0 ? 'pt-4 first:pt-0' : '',
      comment.depth > 0
        ? 'ml-4 pl-4 border-l-2 border-strata-800 hover:border-strata-600 transition-colors'
        : '',
    ]"
  >
    <!-- Comment Card -->
    <div
      class="relative"
      :class="comment.depth === 0 ? 'pb-4 border-b border-strata-800/50' : 'pb-3'"
    >
      <!-- Author Row -->
      <div class="flex items-center gap-2 mb-2">
        <AuthorAvatar
          :author="comment.author"
          size="sm"
          :is-op="comment.is_author_op"
          :source="source"
        />

        <div class="flex items-center gap-1.5 min-w-0 flex-1">
          <span class="text-xs font-medium truncate text-secondary">
            {{ comment.author }}
          </span>

          <span
            v-if="comment.is_author_op"
            class="px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-wide bg-mint/15 text-mint rounded"
          >
            OP
          </span>
        </div>

        <!-- Meta -->
        <div class="flex items-center gap-2 text-[10px] text-tertiary flex-shrink-0">
          <span v-if="comment.score !== 0" class="tabular-nums"> {{ scoreDisplay }} pts </span>
          <span>{{ formattedDate }}</span>
        </div>
      </div>

      <!-- Comment Body -->
      <div
        class="text-[13px] text-secondary/90 leading-[1.65] comment-content"
        :class="{ 'opacity-40 italic': comment.is_deleted }"
        v-html="highlightedContent"
      />
    </div>

    <!-- Nested Children -->
    <div v-if="shouldRenderChildren" class="mt-2 space-y-0">
      <CommentNode
        v-for="(child, index) in comment.children"
        :key="child.id"
        :comment="child"
        :max-depth="maxDepth"
        :keywords="keywords"
        :is-first="index === 0"
        :source="source"
      />
    </div>
  </article>
</template>

<style scoped>
/* Keyword highlighting */
:deep(.keyword-highlight) {
  background-color: color-mix(in srgb, var(--color-mint) 20%, transparent);
  color: var(--color-mint-dim);
  padding: 0.1em 0.2em;
  border-radius: 0.2em;
  font-weight: 500;
}

/* Prose resets for comment content */
.comment-content :deep(p) {
  margin: 0 0 0.75em 0;
}
.comment-content :deep(p:last-child) {
  margin-bottom: 0;
}
.comment-content :deep(a) {
  color: var(--color-mint);
  text-decoration: none;
}
.comment-content :deep(a:hover) {
  text-decoration: underline;
}
.comment-content :deep(code) {
  font-size: 0.9em;
  background: var(--color-strata-800);
  padding: 0.15em 0.35em;
  border-radius: 0.25em;
}
.comment-content :deep(pre) {
  background: var(--color-strata-800);
  padding: 0.75em 1em;
  border-radius: 0.5em;
  overflow-x: auto;
  margin: 0.75em 0;
}
.comment-content :deep(blockquote) {
  border-left: 2px solid var(--color-strata-600);
  padding-left: 1em;
  margin: 0.75em 0;
  color: var(--color-tertiary);
}
</style>
