<script setup lang="ts">
import { computed, onMounted, watch } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { useHead } from '@unhead/vue'
import { ArrowLeft } from 'lucide-vue-next'
import BlogPostHeader from '@/components/blog/BlogPostHeader.vue'
import BlogWaitlistCTA from '@/components/blog/BlogWaitlistCTA.vue'
import { useBlogPosts } from '@/composables/useBlogPosts'
import LogoSvg from '@/assets/logo_mintmine.svg'

const props = defineProps<{
  slug: string
}>()

const router = useRouter()
const { getPostBySlug } = useBlogPosts()

const post = computed(() => getPostBySlug(props.slug))

// Handle 404
watch(
  () => post.value,
  (newPost) => {
    if (!newPost) {
      router.replace('/blog')
    }
  },
  { immediate: true },
)

// Dynamic SEO
useHead(
  computed(() => ({
    title: post.value ? `${post.value.title} | MintMine Blog` : 'MintMine Blog',
    meta: [
      {
        name: 'description',
        content: post.value?.excerpt || '',
      },
      { property: 'og:title', content: post.value?.title || '' },
      { property: 'og:description', content: post.value?.excerpt || '' },
      { property: 'og:image', content: post.value?.coverImage || '' },
      { property: 'og:type', content: 'article' },
      { property: 'article:published_time', content: post.value?.date || '' },
    ],
  })),
)

onMounted(() => {
  document.documentElement.classList.add('dark')
})
</script>

<template>
  <div v-if="post" class="min-h-screen bg-strata-950">
    <!-- Minimal back navigation -->
    <nav class="fixed top-0 left-0 right-0 z-50 bg-strata-950/80 backdrop-blur-lg border-b border-strata-800/50">
      <div class="max-w-3xl mx-auto px-6 py-4">
        <RouterLink
          to="/blog"
          class="inline-flex items-center gap-2 text-slate-400 hover:text-mint transition-colors text-sm font-medium"
        >
          <ArrowLeft :size="16" />
          <span>Back to Blog</span>
        </RouterLink>
      </div>
    </nav>

    <article>
      <BlogPostHeader :post="post" />

      <!-- Article Content -->
      <div class="max-w-3xl mx-auto px-6 py-16">
        <!-- Rendered Markdown Content -->
        <div class="blog-content">
          <component :is="post.component" />
        </div>

        <!-- Waitlist CTA -->
        <BlogWaitlistCTA />
      </div>
    </article>

    <!-- Minimal footer -->
    <footer class="border-t border-strata-800/50 py-12">
      <div class="max-w-3xl mx-auto px-6 text-center">
        <RouterLink to="/" class="inline-flex items-center gap-2 group">
          <img
            :src="LogoSvg"
            alt="MintMine"
            class="h-8 w-auto group-hover:scale-105 transition-transform duration-200"
          />
          <span class="font-extrabold text-lg tracking-tight text-white group-hover:text-mint transition-colors">
            MintMine
          </span>
        </RouterLink>
        <p class="text-slate-500 text-sm mt-3">
          Mining user frustrations to build better products.
        </p>
      </div>
    </footer>
  </div>
</template>
