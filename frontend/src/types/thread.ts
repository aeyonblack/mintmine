/**
 * Thread Detail Types
 *
 * Normalized types for thread detail view (matching backend models).
 */

export type ThreadSource = 'reddit' | 'hackernews' | 'producthunt'

export interface CommentNode {
  id: string
  author: string
  content: string
  score: number
  created_at: string  // ISO date string
  parent_id: string | null
  depth: number
  children: readonly CommentNode[]
  is_author_op: boolean
  is_deleted: boolean
}

export interface ThreadPost {
  id: string
  title: string
  content: string
  author: string
  url: string | null
  score: number
  comment_count: number
  created_at: string  // ISO date string
  metadata: Readonly<Record<string, unknown>>
}

export interface ThreadDetail {
  id: string
  source: ThreadSource
  post: Readonly<ThreadPost>
  comments: readonly CommentNode[]
  total_comments_loaded: number
  fetched_at: string
}

export interface ThreadDetailResponse {
  success: boolean
  thread: ThreadDetail | null
  error: string | null
  message: string
}
