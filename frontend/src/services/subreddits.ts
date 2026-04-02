export function normalizeSubredditKey(value: string): string {
  return value.trim().toLowerCase().replace(/^r\//, '')
}

export function mergeSubredditOptions(primary: string[], fallback: string[]): string[] {
  const fallbackDisplay = new Map<string, string>()
  for (const option of fallback) {
    const key = normalizeSubredditKey(option)
    if (!key || fallbackDisplay.has(key)) continue
    fallbackDisplay.set(key, option)
  }

  const merged: string[] = []
  const seen = new Set<string>()

  for (const option of primary) {
    const key = normalizeSubredditKey(option)
    if (!key || seen.has(key)) continue
    seen.add(key)
    merged.push(fallbackDisplay.get(key) ?? option.replace(/^r\//i, '').trim())
  }

  for (const option of fallback) {
    const key = normalizeSubredditKey(option)
    if (!key || seen.has(key)) continue
    seen.add(key)
    merged.push(option)
  }

  return merged
}
