<script setup lang="ts">
import { computed } from 'vue'
import { Bookmark, MessageSquare, ArrowUp, Star, Shield } from 'lucide-vue-next'
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import AppStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import GooglePlayIcon from '@/assets/google-play-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'

interface Props {
  result: any
  keywords?: string[]
}

const props = defineProps<Props>()
const emit = defineEmits<{
  save: [id: string]
  click: [result: any]
}>()

// Source configuration
const sourceConfig = {
  reddit: {
    name: 'Reddit',
    icon: RedditIcon,
    iconType: 'image',
    color: '#FF4500',
  },
  hackernews: {
    name: 'Hacker News',
    icon: 'hn',
    iconType: 'svg',
    color: '#FF6600',
  },
  producthunt: {
    name: 'Product Hunt',
    icon: ProductHuntIcon,
    iconType: 'image',
    color: '#DA552F',
  },
  googleplay: {
    name: 'Google Play',
    icon: GooglePlayIcon,
    iconType: 'image',
    color: '#01875F',
  },
  appstore: {
    name: 'App Store',
    icon: AppStoreIcon,
    iconType: 'image',
    color: '#0D7EFF',
  },
}

const sourceInfo = computed(() => sourceConfig[props.result.source as keyof typeof sourceConfig])

// Get context-aware snippet around keyword match
const getContextSnippet = (
  text: string,
  keyword: string,
  contextChars: number = 80,
): { snippet: string; matchIndex: number } | null => {
  const lowerText = text.toLowerCase()
  const lowerKeyword = keyword.toLowerCase()
  const matchIndex = lowerText.indexOf(lowerKeyword)

  if (matchIndex === -1) return null

  // Calculate start/end positions for context
  let start = Math.max(0, matchIndex - contextChars)
  let end = Math.min(text.length, matchIndex + keyword.length + contextChars)

  // Adjust to word boundaries
  if (start > 0) {
    const spaceIndex = text.indexOf(' ', start)
    if (spaceIndex !== -1 && spaceIndex < matchIndex) {
      start = spaceIndex + 1
    }
  }
  if (end < text.length) {
    const spaceIndex = text.lastIndexOf(' ', end)
    if (spaceIndex !== -1 && spaceIndex > matchIndex + keyword.length) {
      end = spaceIndex
    }
  }

  let snippet = text.substring(start, end)
  if (start > 0) snippet = '...' + snippet
  if (end < text.length) snippet = snippet + '...'

  return { snippet, matchIndex: matchIndex - start + (start > 0 ? 3 : 0) }
}

// Highlight keywords in text
const highlightKeywords = (text: string, keywordsList: string[]): string => {
  if (!keywordsList || keywordsList.length === 0) return text

  let result = text
  keywordsList.forEach((keyword) => {
    if (keyword.length < 2) return
    const regex = new RegExp(`(${keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi')
    result = result.replace(regex, '<mark class="keyword-highlight">$1</mark>')
  })

  return result
}

// Display content: context snippet for keyword mode, plain text for conversation mode
const highlightedContent = computed(() => {
  const text = props.result.content
  if (!props.keywords || props.keywords.length === 0) {
    // Conversation mode: return plain text (no highlighting)
    return text
  }

  // Keyword mode: find first matching keyword and extract context snippet
  for (const keyword of props.keywords) {
    if (keyword.length < 2) continue
    const contextResult = getContextSnippet(text, keyword)
    if (contextResult) {
      // Found a match - return highlighted snippet
      return highlightKeywords(contextResult.snippet, props.keywords)
    }
  }

  // No keyword match found in content - return first part of text with highlighting
  const truncated = text.length > 250 ? text.substring(0, 250) + '...' : text
  return highlightKeywords(truncated, props.keywords)
})

const highlightedTitle = computed(() => {
  const title = props.result.title || ''
  if (!props.keywords || props.keywords.length === 0) {
    return title
  }
  return highlightKeywords(title, props.keywords)
})

// Format date
const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  const now = new Date()
  const diffTime = now.getTime() - date.getTime()
  const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24))

  if (diffDays < 0) return 'Just now' // Handle future dates gracefully
  if (diffDays === 0) return 'Today'
  if (diffDays === 1) return 'Yesterday'
  if (diffDays < 7) return `${diffDays}d ago`
  if (diffDays < 30) return `${Math.floor(diffDays / 7)}w ago`
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

// Format numbers (1000 -> 1k) with null safety
const formatNumber = (num: number | undefined | null) => {
  if (num == null) return '0'
  if (num >= 1000) {
    return `${(num / 1000).toFixed(1)}k`
  }
  return num.toString()
}
</script>

<template>
  <div
    class="py-5 group border-b border-subtle transition-all duration-200 hover:bg-elevated/30 cursor-pointer"
    @click="emit('click', result)"
  >
    <!-- Header: Source + Save -->
    <div class="flex items-start justify-between gap-3 mb-3">
      <!-- Source Icon + Name -->
      <div class="flex items-center gap-2">
        <div class="w-5 h-5 shrink-0 flex items-center justify-center">
          <img
            v-if="sourceInfo.iconType === 'image'"
            :src="sourceInfo.icon"
            :alt="sourceInfo.name"
            class="w-5 h-5 object-contain"
          />
          <svg
            v-else-if="sourceInfo.icon === 'hn'"
            viewBox="0 0 24 24"
            class="w-5 h-5"
            :style="{ color: sourceInfo.color }"
            fill="currentColor"
          >
            <path
              d="M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"
            />
          </svg>
        </div>
        <span class="text-xs font-medium text-tertiary">{{ sourceInfo.name }}</span>
      </div>

      <!-- Save Button -->
      <button
        @click.stop="emit('save', result.id)"
        class="p-2 rounded-lg hover:bg-elevated transition-all opacity-0 group-hover:opacity-100"
        title="Save to library"
      >
        <Bookmark :size="16" class="text-tertiary hover:text-brand transition-colors" />
      </button>
    </div>

    <!-- Title -->
    <h3
      class="text-base font-semibold text-primary mb-2 line-clamp-2 leading-snug"
      v-html="highlightedTitle"
    />

    <!-- Content with keyword highlighting -->
    <div
      class="text-sm text-secondary leading-relaxed line-clamp-3 mb-4"
      v-html="highlightedContent"
    />

    <!-- Metadata Row -->
    <div class="flex items-center gap-4 text-xs text-muted flex-wrap">
      <!-- Reddit Metadata -->
      <template v-if="result.source === 'reddit'">
        <div class="flex items-center gap-1.5">
          <span class="text-tertiary">r/{{ result.metadata?.subreddit || 'unknown' }}</span>
        </div>
        <div class="flex items-center gap-1">
          <ArrowUp :size="12" />
          <span>{{ formatNumber(result.engagement?.upvotes) }}</span>
        </div>
        <div class="flex items-center gap-1">
          <MessageSquare :size="12" />
          <span>{{ formatNumber(result.engagement?.comments) }}</span>
        </div>
        <span>u/{{ result.author || 'unknown' }}</span>
        <span>{{ formatDate(result.date) }}</span>
      </template>

      <!-- Hacker News Metadata -->
      <template v-else-if="result.source === 'hackernews'">
        <div class="flex items-center gap-1">
          <ArrowUp :size="12" />
          <span>{{ formatNumber(result.engagement?.upvotes) }} points</span>
        </div>
        <div class="flex items-center gap-1">
          <MessageSquare :size="12" />
          <span>{{ formatNumber(result.engagement?.comments) }}</span>
        </div>
        <span>by {{ result.author || 'unknown' }}</span>
        <span>{{ formatDate(result.date) }}</span>
      </template>

      <!-- Product Hunt Metadata -->
      <template v-else-if="result.source === 'producthunt'">
        <div class="flex items-center gap-1">
          <ArrowUp :size="12" />
          <span>{{ formatNumber(result.engagement?.upvotes) }} upvotes</span>
        </div>
        <div class="flex items-center gap-1">
          <MessageSquare :size="12" />
          <span>{{ formatNumber(result.engagement?.comments) }}</span>
        </div>
        <span>{{ formatDate(result.date) }}</span>
      </template>

      <!-- Google Play Metadata -->
      <template v-else-if="result.source === 'googleplay'">
        <div class="flex items-center gap-1">
          <Star :size="12" class="text-amber-400 fill-amber-400" />
          <span>{{ result.metadata?.rating || 0 }}/5</span>
        </div>
        <span v-if="result.metadata?.verified" class="flex items-center gap-1">
          <Shield :size="12" class="text-info" />
          <span>Verified</span>
        </span>
        <span class="text-tertiary flex items-center gap-1.5">
          <img
            v-if="result.metadata?.app_icon"
            :src="result.metadata.app_icon"
            alt="App icon"
            class="w-4 h-4 rounded"
          />
          {{ result.metadata?.appName || result.metadata?.app_name || '' }}
        </span>
        <span>by {{ result.author || 'unknown' }}</span>
        <span>{{ formatDate(result.date) }}</span>
      </template>

      <!-- App Store Metadata -->
      <template v-else-if="result.source === 'appstore'">
        <div class="flex items-center gap-1">
          <Star :size="12" class="text-amber-400 fill-amber-400" />
          <span>{{ result.metadata?.rating || 0 }}/5</span>
        </div>
        <span v-if="result.metadata?.verified" class="flex items-center gap-1">
          <Shield :size="12" class="text-info" />
          <span>Verified</span>
        </span>
        <span class="text-tertiary flex items-center gap-1.5">
          <img
            v-if="result.metadata?.app_icon"
            :src="result.metadata.app_icon"
            alt="App icon"
            class="w-4 h-4 rounded"
          />
          {{ result.metadata?.appName || result.metadata?.app_name || '' }}
        </span>
        <span>by {{ result.author || 'unknown' }}</span>
        <span>{{ formatDate(result.date) }}</span>
      </template>
    </div>
  </div>
</template>

<style scoped>
/* Keyword highlighting with brand color */
:deep(.keyword-highlight) {
  background-color: color-mix(in srgb, var(--color-mint) 30%, transparent);
  color: var(--color-mint-dim);
  font-weight: 600;
  padding: 0.125rem 0.25rem;
  border-radius: 0.25rem;
}

/* Line clamp utilities */
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.line-clamp-3 {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
