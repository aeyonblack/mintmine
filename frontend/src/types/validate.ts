// Intensity levels for issue cards
export type Intensity = 'Critical' | 'High' | 'Medium' | 'Low'

// Side panel navigation views
export type SidePanelView = 'history' | 'projects'

// Project definition
export interface Project {
  id: string
  name: string
  context: string
  createdAt: number
  updatedAt: number
}

// Data source definition
export interface DataSource {
  id: string
  name: string
  icon: string
  color: string
}

// Cluster option for result grouping
export interface ClusterOption {
  id: string
  name: string
  description: string
  icon: string
  color: string
}

// Comment/evidence from a source
export interface Comment {
  source: string
  text: string
  author: string
  url: string
  upvotes?: number
  timeAgo: string
}

// Kanban card for the issue board
export interface KanbanCard {
  id: string
  title: string
  summary: string
  intensity: Intensity
  count: number
  sources: string[]
  comments: Comment[]
}

// Kanban column definition
export interface KanbanColumn {
  id: string
  name: string
  icon: string
  color: string
  cards: KanbanCard[]
}

// Kanban results - now dynamic based on selected clusters
export type KanbanResults = Record<string, KanbanCard[]>

export type TimePeriod = 'last_7_days' | 'last_30_days' | 'last_3_months' | 'last_6_months' | 'last_year' | 'all_time'

// Research plan for the planning state
export interface ResearchPlan {
  context: string
  keywords: string[]
  suggestedSources: string[]
}

// Original types (kept for backward compatibility)
export interface Signal {
  subreddit: string
  text: string
  upvotes: number
  url: string
  timeAgo: string
  author: string
}

export interface PainPoint {
  description: string
  mentions: number
  severity: 'high' | 'medium' | 'low'
}

export interface Opportunity {
  title: string
  score: number
  mentions: number
}

export interface SourceSummary {
  name: string
  count: number
  icon: string
}

export interface ValidationResult {
  query: string
  demandScore: number
  demandLabel: string
  sources: SourceSummary[]
  signals: Signal[]
  painPoints: PainPoint[]
  opportunities: Opportunity[]
  summary: string
  kanban: KanbanResults
  selectedClusters: string[]
}

// Updated state to include planning
export type ValidationState = 'idle' | 'planning' | 'scanning' | 'results'

// Individual research entry within a session
export interface ResearchEntry {
  id: string
  query: string
  state: ValidationState
  plan: ResearchPlan | null
  result: ValidationResult | null
  selectedSources: string[]
  selectedClusters: string[]
  selectedTimePeriod: TimePeriod
  scanProgress: number
  scanSources: SourceSummary[]
  currentSource: string
  createdAt: number
}

// Research session containing multiple research entries
export interface ResearchSession {
  id: string
  entries: ResearchEntry[]
  activeEntryId: string | null
  createdAt: number
  projectId?: string
}

// Helper type to get the latest entry's query for display
export function getSessionDisplayQuery(session: ResearchSession): string {
  return session.entries[0]?.query || 'Untitled Research'
}

// Helper to get the active entry
export function getActiveEntry(session: ResearchSession): ResearchEntry | null {
  if (!session.activeEntryId) return null
  return session.entries.find(e => e.id === session.activeEntryId) || null
}
