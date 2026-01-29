<script setup lang="ts">
/**
 * AuthorAvatar
 *
 * Deterministic avatar based on author name.
 * Generates consistent colors per author.
 */
import { computed } from 'vue'

const props = defineProps<{
  author: string
  size?: 'sm' | 'md' | 'lg'
  isOp?: boolean
}>()

// Size mappings
const sizeClasses = {
  sm: 'w-6 h-6 text-[10px]',
  md: 'w-8 h-8 text-xs',
  lg: 'w-10 h-10 text-sm',
}

// Generate deterministic color from author name
const avatarStyle = computed(() => {
  const hash = props.author.split('').reduce((acc, char) => {
    return char.charCodeAt(0) + ((acc << 5) - acc)
  }, 0)

  // Generate hue from hash (0-360)
  const hue = Math.abs(hash % 360)
  // Keep saturation and lightness consistent for dark theme
  return {
    backgroundColor: `hsl(${hue}, 65%, 25%)`,
    color: `hsl(${hue}, 80%, 70%)`,
  }
})

// Get initials (max 2 chars)
const initials = computed(() => {
  const name = props.author.replace(/[[\]]/g, '').trim()
  if (!name || name === 'deleted' || name === 'unknown') return '?'

  const parts = name.split(/[\s_-]/)
  if (parts.length >= 2 && parts[0]?.[0] && parts[1]?.[0]) {
    return (parts[0][0] + parts[1][0]).toUpperCase()
  }
  return name.slice(0, 2).toUpperCase()
})
</script>

<template>
  <div
    class="rounded-full flex items-center justify-center font-medium flex-shrink-0"
    :class="[sizeClasses[size || 'md'], isOp ? 'ring-2 ring-mint/50' : '']"
    :style="avatarStyle"
    :title="author"
  >
    {{ initials }}
  </div>
</template>
