<script setup lang="ts">
import { RouterLink } from 'vue-router'
import { Calendar, Clock } from 'lucide-vue-next'
import type { BlogPostMeta } from '@/types/blog'

defineProps<{
  post: BlogPostMeta
}>()

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}
</script>

<template>
  <RouterLink
    :to="`/blog/${post.slug}`"
    class="group block relative rounded-2xl bg-strata-900/80 border border-strata-800 hover:border-mint/30 transition-all duration-300 hover:shadow-xl hover:shadow-mint/5 overflow-hidden"
  >
    <!-- Cover Image (if exists) -->
    <div
      v-if="post.coverImage"
      class="relative aspect-[16/9] overflow-hidden"
    >
      <img
        :src="post.coverImage"
        :alt="post.coverAlt || post.title"
        class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
        loading="lazy"
      />
      <div class="absolute inset-0 bg-gradient-to-t from-strata-900 via-strata-900/20 to-transparent" />
    </div>

    <!-- Content -->
    <div class="p-6">
      <h3
        class="text-white font-bold text-lg sm:text-xl mb-3 group-hover:text-mint transition-colors line-clamp-2"
      >
        {{ post.title }}
      </h3>

      <p class="text-slate-400 text-sm sm:text-base leading-relaxed mb-4 line-clamp-3">
        {{ post.excerpt }}
      </p>

      <!-- Meta -->
      <div class="flex items-center gap-4 text-sm text-slate-500">
        <span class="flex items-center gap-1.5">
          <Calendar :size="14" />
          {{ formatDate(post.date) }}
        </span>
        <span v-if="post.readingTime" class="flex items-center gap-1.5">
          <Clock :size="14" />
          {{ post.readingTime }} min read
        </span>
      </div>
    </div>

    <!-- Hover glow -->
    <div
      class="absolute -inset-px rounded-2xl bg-gradient-to-br from-mint/10 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none"
    />
  </RouterLink>
</template>
