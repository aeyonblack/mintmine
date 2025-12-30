import { computed } from 'vue'
import type { BlogPostMeta, BlogPost, PaginatedPosts } from '@/types/blog'

// Import all markdown files at build time using Vite's glob import
// With exportFrontmatter: true, each property is exported individually
const postModules = import.meta.glob<{
  title: string
  slug: string
  date: string
  excerpt: string
  coverImage?: string
  coverAlt?: string
  author?: string
  readingTime?: number
  published?: boolean
  default: BlogPost['component']
}>('/src/content/blog/posts/*.md', { eager: true })

export function useBlogPosts() {
  // Parse and sort all posts
  const allPosts = computed<BlogPostMeta[]>(() => {
    return Object.values(postModules)
      .map((module) => ({
        title: module.title,
        slug: module.slug,
        date: module.date,
        excerpt: module.excerpt,
        coverImage: module.coverImage,
        coverAlt: module.coverAlt,
        author: module.author,
        readingTime: module.readingTime,
        published: module.published,
      }))
      .filter((post) => post.title && post.published !== false)
      .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())
  })

  // Get paginated posts
  const getPaginatedPosts = (page: number = 1, perPage: number = 12): PaginatedPosts => {
    const start = (page - 1) * perPage
    const end = start + perPage
    const paginatedPosts = allPosts.value.slice(start, end)

    return {
      posts: paginatedPosts,
      currentPage: page,
      totalPages: Math.ceil(allPosts.value.length / perPage),
      totalPosts: allPosts.value.length,
    }
  }

  // Get single post by slug
  const getPostBySlug = (slug: string): BlogPost | null => {
    const modulePath = Object.keys(postModules).find((path) => {
      const module = postModules[path]
      return module?.slug === slug
    })

    if (!modulePath) return null

    const module = postModules[modulePath]
    if (!module) return null

    return {
      title: module.title,
      slug: module.slug,
      date: module.date,
      excerpt: module.excerpt,
      coverImage: module.coverImage,
      coverAlt: module.coverAlt,
      author: module.author,
      readingTime: module.readingTime,
      published: module.published,
      component: module.default,
    }
  }

  // Get recent posts for sidebar/footer
  const getRecentPosts = (count: number = 5): BlogPostMeta[] => {
    return allPosts.value.slice(0, count)
  }

  return {
    allPosts,
    getPaginatedPosts,
    getPostBySlug,
    getRecentPosts,
  }
}
