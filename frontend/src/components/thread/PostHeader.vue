<script setup lang="ts">
/**
 * PostHeader
 *
 * Displays the main post/story at the top of thread detail.
 * Clean, minimal design with keyword highlighting.
 */
import { computed } from 'vue'
import { MessageCircle, ArrowUp, ExternalLink } from 'lucide-vue-next'
import AuthorAvatar from './AuthorAvatar.vue'
import type { ThreadPost, ThreadSource } from '@/types/thread'

const props = defineProps<{
  post: ThreadPost
  source: ThreadSource
  keywords?: string[]
}>()

// Source-specific score label
const scoreLabel = computed(() => {
  if (props.source === 'producthunt') return 'upvotes'
  if (props.source === 'hackernews') return 'points'
  return 'points'
})

// Format date
const formattedDate = computed(() => {
  const date = new Date(props.post.created_at)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))

  if (diffDays < 1) {
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
    return diffHours < 1 ? 'just now' : `${diffHours}h ago`
  }
  if (diffDays < 7) return `${diffDays}d ago`
  if (diffDays < 30) return `${Math.floor(diffDays / 7)}w ago`
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
})

// Get subreddit from metadata if Reddit
const subreddit = computed(() => {
  if (props.source === 'reddit' && props.post.metadata?.subreddit) {
    return `r/${props.post.metadata.subreddit}`
  }
  return null
})

// Highlight keywords in content
const highlightedContent = computed(() => {
  if (!props.post.content) return ''

  let content = props.post.content
  if (!props.keywords || props.keywords.length === 0) return content

  props.keywords.forEach((keyword) => {
    if (keyword.length < 2) return
    const regex = new RegExp(`(${keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi')
    content = content.replace(regex, '<mark class="keyword-highlight">$1</mark>')
  })

  return content
})

// Format score
const formattedScore = computed(() => {
  const score = props.post.score
  if (score >= 1000) return `${(score / 1000).toFixed(1)}k`
  return score.toString()
})
</script>

<template>
  <article class="post-header">
    <!-- Source & Context Row -->
    <div class="flex items-center gap-2 mb-4">
      <!-- Brand Icon -->
      <div class="w-5 h-5 shrink-0 flex items-center justify-center">
        <img
          v-if="source === 'reddit'"
          src="@/assets/reddit-color-svgrepo-com.svg"
          alt="Reddit"
          class="w-5 h-5 object-contain"
        />
        <img
          v-else-if="source === 'producthunt'"
          src="@/assets/product-hunt-vertical-logo-red.png"
          alt="Product Hunt"
          class="w-5 h-5 object-contain"
        />
        <svg
          v-else-if="source === 'hackernews'"
          viewBox="0 0 24 24"
          class="w-5 h-5 text-[#FF6600]"
          fill="currentColor"
        >
          <path
            d="M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"
          />
        </svg>
      </div>
      <span v-if="subreddit" class="text-xs text-tertiary font-medium">{{ subreddit }}</span>
      <span class="text-[10px] text-tertiary">·</span>
      <span class="text-[10px] text-tertiary">{{ formattedDate }}</span>
    </div>

    <!-- Title -->
    <h1 class="text-xl font-semibold text-primary leading-snug mb-4">
      {{ post.title }}
    </h1>

    <!-- Author Row -->
    <div class="flex items-center gap-3 mb-5">
      <AuthorAvatar :author="post.author" size="md" :source="source" />
      <div class="min-w-0 flex-1">
        <div class="text-sm font-medium text-secondary">{{ post.author }}</div>
      </div>

      <!-- Stats -->
      <div class="flex items-center gap-3 text-xs text-tertiary">
        <span class="flex items-center gap-1">
          <ArrowUp :size="13" class="text-tertiary" />
          <span class="tabular-nums">{{ formattedScore }}</span>
          <span class="hidden sm:inline">{{ scoreLabel }}</span>
        </span>
        <span class="flex items-center gap-1">
          <MessageCircle :size="13" class="text-tertiary" />
          <span class="tabular-nums">{{ post.comment_count }}</span>
        </span>
        <a
          v-if="post.url"
          :href="post.url"
          target="_blank"
          rel="noopener noreferrer"
          class="flex items-center gap-1 hover:text-mint transition-colors"
        >
          <ExternalLink :size="13" />
        </a>
      </div>
    </div>

    <!-- Content (if any) -->
    <div
      v-if="post.content"
      class="text-[15px] text-secondary/90 leading-[1.72] post-content"
      v-html="highlightedContent"
    />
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

/* Post content prose styles */
.post-content :deep(p) {
  margin: 0 0 1em 0;
}
.post-content :deep(p:last-child) {
  margin-bottom: 0;
}
.post-content :deep(a) {
  color: var(--color-mint);
  text-decoration: none;
}
.post-content :deep(a:hover) {
  text-decoration: underline;
}
.post-content :deep(code) {
  font-size: 0.9em;
  background: var(--color-strata-800);
  padding: 0.15em 0.35em;
  border-radius: 0.25em;
}
.post-content :deep(pre) {
  background: var(--color-strata-800);
  padding: 1em;
  border-radius: 0.5em;
  overflow-x: auto;
  margin: 1em 0;
}
.post-content :deep(blockquote) {
  border-left: 3px solid var(--color-strata-600);
  padding-left: 1em;
  margin: 1em 0;
  color: var(--color-tertiary);
}
.post-content :deep(ul),
.post-content :deep(ol) {
  padding-left: 1.5em;
  margin: 0.75em 0;
}
.post-content :deep(li) {
  margin: 0.25em 0;
}
</style>
