/**
 * Thread Insights Types
 *
 * Types for thread analysis features: Overview, Keywords, and Opportunities tabs.
 */

export interface ThreadSentiment {
  positive: number
  neutral: number
  negative: number
}

export interface ThreadKeyword {
  id: string
  word: string
  count: number
  relevance: number
  category: 'feature' | 'pain' | 'general' | 'competitor'
  trend: 'up' | 'down' | 'stable'
}

export interface ThreadLead {
  id: string
  author: string
  commentId: string
  commentSnippet: string
  painPoint: string
  /** Buying signal strength from 1-10 */
  signalStrength: number
}

export interface ThreadInsights {
  sentiment: ThreadSentiment
  keywords: ThreadKeyword[]
  /** AI-generated summary, null if <10 comments */
  aiSummary: string | null
  leads: ThreadLead[]
}
