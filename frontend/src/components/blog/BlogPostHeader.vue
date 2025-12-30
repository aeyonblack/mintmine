<script setup lang="ts">
import type { BlogPostMeta } from '@/types/blog'
import ProfileAvatar from '@/assets/profile_avatar.png'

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

const twitterUrl = 'https://x.com/tanya_masvita'
</script>

<template>
  <header class="relative">
    <!-- Cover Image (full width) -->
    <div
      v-if="post.coverImage"
      class="relative w-full h-[60vh] overflow-hidden"
    >
      <img
        :src="post.coverImage"
        :alt="post.coverAlt || post.title"
        class="w-full h-full object-cover"
      />
      <div
        class="absolute inset-0 bg-gradient-to-t from-strata-950 via-strata-950/60 to-strata-950/20"
      />

      <!-- Title overlay on image -->
      <div class="absolute bottom-0 left-0 right-0 pb-12">
        <div class="max-w-3xl mx-auto px-6">
          <h1
            class="text-4xl sm:text-5xl lg:text-6xl font-black text-white mb-6 leading-[1.1] tracking-tight"
          >
            {{ post.title }}
          </h1>

          <!-- Author & Meta -->
          <div class="flex items-center gap-4">
            <img
              :src="ProfileAvatar"
              alt="Author"
              class="w-12 h-12 rounded-full object-cover border-2 border-strata-700"
            />
            <div>
              <div class="flex items-center gap-3 text-sm">
                <span v-if="post.author" class="font-semibold text-white">
                  {{ post.author }}
                </span>
                <span class="text-slate-500">·</span>
                <span class="text-slate-400">{{ formatDate(post.date) }}</span>
                <span v-if="post.readingTime" class="text-slate-500">·</span>
                <span v-if="post.readingTime" class="text-slate-400">
                  {{ post.readingTime }} min read
                </span>
              </div>
              <a
                :href="twitterUrl"
                target="_blank"
                rel="noopener noreferrer"
                class="text-sm text-mint hover:text-mint-glow transition-colors"
              >
                @tanya_masvita
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- No cover image variant -->
    <div v-else class="pt-24 pb-12">
      <div class="max-w-3xl mx-auto px-6 text-center">
        <h1
          class="text-4xl sm:text-5xl lg:text-6xl font-black text-white mb-8 leading-[1.1] tracking-tight"
        >
          {{ post.title }}
        </h1>

        <!-- Author & Meta (centered) -->
        <div class="flex items-center justify-center gap-4">
          <img
            :src="ProfileAvatar"
            alt="Author"
            class="w-12 h-12 rounded-full object-cover border-2 border-strata-700"
          />
          <div class="text-left">
            <div class="flex items-center gap-3 text-sm">
              <span v-if="post.author" class="font-semibold text-white">
                {{ post.author }}
              </span>
              <span class="text-slate-500">·</span>
              <span class="text-slate-400">{{ formatDate(post.date) }}</span>
              <span v-if="post.readingTime" class="text-slate-500">·</span>
              <span v-if="post.readingTime" class="text-slate-400">
                {{ post.readingTime }} min read
              </span>
            </div>
            <a
              :href="twitterUrl"
              target="_blank"
              rel="noopener noreferrer"
              class="text-sm text-mint hover:text-mint-glow transition-colors"
            >
              @tanya_masvita
            </a>
          </div>
        </div>
      </div>
    </div>
  </header>
</template>
