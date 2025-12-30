<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useHead } from '@unhead/vue'
import { BookOpen } from 'lucide-vue-next'
import LandingNavbar from '@/components/landing/LandingNavbar.vue'
import LandingFooter from '@/components/landing/LandingFooter.vue'
import BlogPostCard from '@/components/blog/BlogPostCard.vue'
import BlogPagination from '@/components/blog/BlogPagination.vue'
import { useBlogPosts } from '@/composables/useBlogPosts'

const route = useRoute()
const { getPaginatedPosts } = useBlogPosts()

const POSTS_PER_PAGE = 12

const currentPage = computed(() => {
  const page = Number(route.query.page) || 1
  return Math.max(1, page)
})

const paginatedData = computed(() => {
  return getPaginatedPosts(currentPage.value, POSTS_PER_PAGE)
})

useHead({
  title: 'Blog | MintMine',
  meta: [
    {
      name: 'description',
      content:
        'Insights on finding product ideas, data pipelines, AI automation, and building with MintMine.',
    },
    { property: 'og:title', content: 'MintMine Blog' },
    {
      property: 'og:description',
      content:
        'Insights on finding product ideas, data pipelines, AI automation, and building with MintMine.',
    },
  ],
})

onMounted(() => {
  document.documentElement.classList.add('dark')
})
</script>

<template>
  <div class="min-h-screen bg-strata-950 text-slate-200">
    <LandingNavbar />

    <main class="pt-28 pb-16">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <!-- Header -->
        <header class="text-center mb-16">
          <div
            class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-strata-800/80 border border-strata-700 text-xs font-medium text-mint mb-6"
          >
            <BookOpen :size="12" />
            <span>Blog</span>
          </div>

          <h1 class="text-4xl sm:text-5xl lg:text-6xl font-black text-white mb-4">
            The <span class="text-mint">MintMine</span> Blog
          </h1>
          <p class="text-lg text-slate-400 max-w-2xl mx-auto">
            Insights on finding product ideas, building data pipelines, and turning user
            frustrations into features.
          </p>
        </header>

        <!-- Posts Grid -->
        <div
          v-if="paginatedData.posts.length > 0"
          class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          <BlogPostCard
            v-for="post in paginatedData.posts"
            :key="post.slug"
            :post="post"
          />
        </div>

        <!-- Empty state -->
        <div v-else class="text-center py-16">
          <p class="text-slate-500 text-lg">No posts yet. Check back soon!</p>
        </div>

        <!-- Pagination -->
        <BlogPagination
          v-if="paginatedData.totalPages > 1"
          :current-page="paginatedData.currentPage"
          :total-pages="paginatedData.totalPages"
        />
      </div>
    </main>

    <LandingFooter
      twitter-url="https://x.com/tanya_masvita"
      linkedin-url="https://www.linkedin.com/in/tanya-masvita/"
      github-url="https://github.com/aeyonblack/mintmine-community"
    />
  </div>
</template>
