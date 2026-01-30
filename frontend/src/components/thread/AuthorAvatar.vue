<script setup lang="ts">
/**
 * AuthorAvatar
 *
 * Deterministic avatar using DiceBear API for stylized SVG faces.
 * Falls back to initials if image fails to load.
 */
import { computed, ref } from 'vue'

const props = defineProps<{
  author: string
  size?: 'sm' | 'md' | 'lg'
  isOp?: boolean
  source?: string // reddit, hackernews, producthunt
}>()

// Size mappings
const sizeClasses = {
  sm: 'w-6 h-6 text-[10px]',
  md: 'w-8 h-8 text-xs',
  lg: 'w-10 h-10 text-sm',
}

// Track if avatar image failed to load
const imageError = ref(false)

// Generate DiceBear avatar URL
// Using 'thumbs' style for friendly, unique faces
const avatarUrl = computed(() => {
  // Clean the author name for use as seed
  const seed = encodeURIComponent(props.author.toLowerCase().trim())

  // Choose style based on source for variety
  const styles = {
    reddit: 'bottts', // Robot style for Reddit
    hackernews: 'identicon', // Geometric for HN
    producthunt: 'thumbs', // Friendly faces for PH
    default: 'avataaars', // Human avatars
  }

  const style = styles[props.source as keyof typeof styles] || styles.default

  // DiceBear API v7 URL
  return `https://api.dicebear.com/7.x/${style}/svg?seed=${seed}&backgroundColor=transparent`
})

// Fallback: Generate deterministic color from author name
const avatarStyle = computed(() => {
  const hash = props.author.split('').reduce((acc, char) => {
    return char.charCodeAt(0) + ((acc << 5) - acc)
  }, 0)

  const hue = Math.abs(hash % 360)
  return {
    backgroundColor: `hsl(${hue}, 65%, 25%)`,
    color: `hsl(${hue}, 80%, 70%)`,
  }
})

// Get initials for fallback (max 2 chars)
const initials = computed(() => {
  const name = props.author.replace(/[[\]]/g, '').trim()
  if (!name || name === 'deleted' || name === 'unknown') return '?'

  const parts = name.split(/[\s_-]/)
  if (parts.length >= 2 && parts[0]?.[0] && parts[1]?.[0]) {
    return (parts[0][0] + parts[1][0]).toUpperCase()
  }
  return name.slice(0, 2).toUpperCase()
})

const handleImageError = () => {
  imageError.value = true
}
</script>

<template>
  <div
    class="rounded-full flex items-center justify-center font-medium flex-shrink-0 overflow-hidden"
    :class="sizeClasses[size || 'md']"
    :style="imageError ? avatarStyle : { backgroundColor: 'transparent' }"
    :title="author"
  >
    <!-- DiceBear SVG Avatar -->
    <img
      v-if="!imageError"
      :src="avatarUrl"
      :alt="author"
      class="w-full h-full object-cover"
      @error="handleImageError"
    />
    <!-- Fallback to initials -->
    <span v-else>{{ initials }}</span>
  </div>
</template>
