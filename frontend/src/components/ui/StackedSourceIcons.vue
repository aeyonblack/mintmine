<script setup lang="ts">
import { computed } from 'vue'
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'

/**
 * Stacked Source Icons Component
 * Displays source icons in a stacked layout
 * Reusable across search input and alert items
 */

interface SourceOption {
  id: string
  name: string
  icon: string
  iconType: 'image' | 'svg'
}

const props = defineProps<{
  sources: string[]
  size?: 'sm' | 'md' | 'lg'
}>()

// Source configuration (only sources with available icons)
const sourceConfig: Record<string, SourceOption> = {
  reddit: {
    id: 'reddit',
    name: 'Reddit',
    icon: RedditIcon,
    iconType: 'image',
  },
  hackernews: {
    id: 'hackernews',
    name: 'Hacker News',
    icon: 'hn',
    iconType: 'svg',
  },
  producthunt: {
    id: 'producthunt',
    name: 'Product Hunt',
    icon: ProductHuntIcon,
    iconType: 'image',
  },
}

const selectedSourcesData = computed(() => {
  return props.sources
    .map((id) => sourceConfig[id])
    .filter(Boolean)
})

const sizeClasses = computed(() => {
  switch (props.size) {
    case 'sm':
      return {
        container: 'w-6 h-6',
        icon: 'w-3 h-3',
      }
    case 'lg':
      return {
        container: 'w-10 h-10',
        icon: 'w-5 h-5',
      }
    default: // md
      return {
        container: 'w-8 h-8',
        icon: 'w-4 h-4',
      }
  }
})
</script>

<template>
  <div v-if="selectedSourcesData.length > 0" class="flex items-center -space-x-2">
    <div
      v-for="(source, index) in selectedSourcesData"
      :key="source?.id"
      class="rounded-full bg-elevated border-2 border-surface flex items-center justify-center shadow-lg hover:z-10 transition-all hover:scale-110"
      :class="sizeClasses.container"
      :style="{ zIndex: selectedSourcesData.length - index }"
      :title="source?.name"
    >
      <img
        v-if="source?.iconType === 'image'"
        :src="source.icon"
        :alt="source.name"
        class="object-contain"
        :class="sizeClasses.icon"
      />
      <svg
        v-else-if="source?.icon === 'hn'"
        viewBox="0 0 24 24"
        class="text-[#FF6600]"
        :class="sizeClasses.icon"
        fill="currentColor"
      >
        <path
          d="M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"
        />
      </svg>
    </div>
  </div>
</template>
