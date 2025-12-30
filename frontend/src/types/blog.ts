export interface BlogPostMeta {
  title: string
  slug: string
  date: string
  excerpt: string
  coverImage?: string
  coverAlt?: string
  author?: string
  readingTime?: number
  published?: boolean
}

export interface BlogPost extends BlogPostMeta {
  component: ReturnType<typeof import('vue').defineComponent>
}

export interface PaginatedPosts {
  posts: BlogPostMeta[]
  totalPages: number
  currentPage: number
  totalPosts: number
}
