import { normalizeSubredditKey } from '@/services/subreddits'

export const MAX_SELECTED_SUBREDDITS = 5

export function normalizeSelectedSubreddits(values: string[]): string[] {
  const normalized: string[] = []
  const seen = new Set<string>()

  for (const value of values) {
    if (normalized.length >= MAX_SELECTED_SUBREDDITS) break

    const key = normalizeSubredditKey(value)
    if (!key || seen.has(key)) continue
    seen.add(key)
    normalized.push(key)
  }

  return normalized
}

export function isSubredditSelected(selected: string[], value: string): boolean {
  const key = normalizeSubredditKey(value)
  if (!key) return false
  return normalizeSelectedSubreddits(selected).includes(key)
}

export function toggleSubredditSelection(selected: string[], value: string): string[] {
  const key = normalizeSubredditKey(value)
  if (!key) return normalizeSelectedSubreddits(selected)

  const normalized = normalizeSelectedSubreddits(selected)
  const index = normalized.indexOf(key)

  if (index >= 0) {
    normalized.splice(index, 1)
    return normalized
  }

  if (normalized.length >= MAX_SELECTED_SUBREDDITS) {
    return normalized
  }

  normalized.push(key)
  return normalized
}

export function hasReachedSelectedSubredditLimit(selected: string[]): boolean {
  return normalizeSelectedSubreddits(selected).length >= MAX_SELECTED_SUBREDDITS
}

export function canSelectSubreddit(selected: string[], value: string): boolean {
  if (isSubredditSelected(selected, value)) return true
  return !hasReachedSelectedSubredditLimit(selected)
}

export function areSubredditSelectionsEqual(left: string[], right: string[]): boolean {
  const a = normalizeSelectedSubreddits(left).sort()
  const b = normalizeSelectedSubreddits(right).sort()

  if (a.length !== b.length) return false

  return a.every((value, index) => value === b[index])
}
