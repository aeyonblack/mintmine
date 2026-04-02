import type { AppAuthUser } from '@/services/auth'
import type { SearchReach, TimeRange } from '@/types/search'

export const ALL_SEARCH_TIME_RANGES: TimeRange[] = [
  'day',
  'week',
  'month',
  '3months',
  '6months',
  'year',
  'all',
]

const SEARCH_REACHES_BY_TIME_RANGE: Record<TimeRange, SearchReach[]> = {
  day: ['quick'],
  week: ['quick'],
  month: ['quick', 'standard'],
  '3months': ['quick', 'standard'],
  '6months': ['quick', 'standard', 'deep'],
  year: ['quick', 'standard', 'deep'],
  all: ['quick', 'standard', 'deep'],
}

const BUILDER_SEARCH_TIME_RANGES: TimeRange[] = ['day', 'week', 'month']
const BUILDER_SEARCH_REACHES: SearchReach[] = ['quick', 'standard']

export const PRO_REALTIME_INTERVAL_OPTIONS = [
  { value: 60, label: 'Every hour', shortLabel: '1 hour' },
  { value: 180, label: 'Every 3 hours', shortLabel: '3 hours' },
  { value: 300, label: 'Every 5 hours', shortLabel: '5 hours' },
  { value: 420, label: 'Every 7 hours', shortLabel: '7 hours' },
] as const

export type SupportedRealtimeIntervalMinutes = (typeof PRO_REALTIME_INTERVAL_OPTIONS)[number]['value']

export function isBuilderPlanActive(user: AppAuthUser | null | undefined): boolean {
  return user?.subscription_status === 'active' && user?.plan_slug === 'builder'
}

export function hasProPlanAccess(user: AppAuthUser | null | undefined): boolean {
  return user?.subscription_status === 'active' && user?.plan_slug === 'pro'
}

export function getAllowedSearchTimeRanges(user: AppAuthUser | null | undefined): TimeRange[] {
  if (isBuilderPlanActive(user)) {
    return BUILDER_SEARCH_TIME_RANGES
  }
  return ALL_SEARCH_TIME_RANGES
}

export function getAllowedSearchReaches(
  user: AppAuthUser | null | undefined,
  timeRange: TimeRange,
): SearchReach[] {
  const baseReaches = SEARCH_REACHES_BY_TIME_RANGE[timeRange]
  if (isBuilderPlanActive(user)) {
    return baseReaches.filter((reach) => BUILDER_SEARCH_REACHES.includes(reach))
  }
  return baseReaches
}

export function isSupportedRealtimeInterval(
  value: number | null | undefined,
): value is SupportedRealtimeIntervalMinutes {
  return PRO_REALTIME_INTERVAL_OPTIONS.some((option) => option.value === value)
}
