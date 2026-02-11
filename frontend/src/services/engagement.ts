import { ENDPOINTS, get, post } from '@/services/api'
import type {
  EngagementActivityResponse,
  EngagementChannelsResponse,
  EngagementEventCreateRequest,
  EngagementOverview,
  EngagementRange,
  EngagementTimeSeriesResponse,
} from '@/types/engagement'

interface RangeQuery {
  range: EngagementRange
}

type ResultOpenTrackInput = {
  source?: unknown
  source_id?: unknown
  id?: unknown
  url?: unknown
}

const KNOWN_RESULT_SOURCES = new Set([
  'reddit',
  'hackernews',
  'producthunt',
  'googleplay',
  'appstore',
])

function coerceText(value: unknown): string {
  if (value === null || value === undefined) return ''
  return String(value).trim()
}

function normalizeResultSource(value: unknown): string {
  const source = coerceText(value).toLowerCase()
  if (!source) return ''
  return source.replace(/\s+/g, '')
}

function normalizeResultUrl(value: unknown): string {
  const rawUrl = coerceText(value)
  if (!rawUrl) return ''

  try {
    const parsed = new URL(rawUrl)
    const host = parsed.hostname.toLowerCase().replace(/^www\./, '')
    const path = parsed.pathname.replace(/\/+$/, '').toLowerCase()
    if (!host) return ''
    return path ? `${host}${path}` : host
  } catch {
    return ''
  }
}

function inferSourceFromUrl(normalizedUrl: string): string {
  if (!normalizedUrl) return ''
  if (normalizedUrl.startsWith('reddit.com/')) return 'reddit'
  if (normalizedUrl.startsWith('news.ycombinator.com/')) return 'hackernews'
  if (normalizedUrl.startsWith('producthunt.com/')) return 'producthunt'
  if (normalizedUrl.startsWith('play.google.com/')) return 'googleplay'
  if (normalizedUrl.startsWith('apps.apple.com/')) return 'appstore'
  return ''
}

function normalizeResultKey(input: ResultOpenTrackInput): string | null {
  const rawResultId = coerceText(input.source_id) || coerceText(input.id)
  const normalizedUrl = normalizeResultUrl(input.url)
  let normalizedSource = normalizeResultSource(input.source)

  if (!normalizedSource) {
    normalizedSource = inferSourceFromUrl(normalizedUrl)
  }

  if (rawResultId) {
    const normalizedResultId = rawResultId.toLowerCase()

    if (normalizedResultId.includes(':')) {
      const [prefix, ...rest] = normalizedResultId.split(':')
      const suffix = rest.join(':')
      if (KNOWN_RESULT_SOURCES.has(prefix) && suffix) {
        return `${prefix}:${suffix}`
      }
      return normalizedResultId
    }

    if (normalizedSource) {
      return `${normalizedSource}:${normalizedResultId}`
    }

    return `id:${normalizedResultId}`
  }

  if (normalizedUrl) {
    if (normalizedSource) {
      return `${normalizedSource}:url:${normalizedUrl}`
    }
    return `url:${normalizedUrl}`
  }

  return null
}

function withRange(path: string, range: EngagementRange): string {
  const params = new URLSearchParams({ range })
  return `${path}?${params.toString()}`
}

export async function getEngagementOverview(query: RangeQuery): Promise<EngagementOverview> {
  return get<EngagementOverview>(withRange(ENDPOINTS.engagementOverview, query.range))
}

export async function getEngagementTimeseries(
  query: RangeQuery,
): Promise<EngagementTimeSeriesResponse> {
  return get<EngagementTimeSeriesResponse>(withRange(ENDPOINTS.engagementTimeseries, query.range))
}

export async function getEngagementChannels(
  query: RangeQuery,
): Promise<EngagementChannelsResponse> {
  return get<EngagementChannelsResponse>(withRange(ENDPOINTS.engagementChannels, query.range))
}

export async function getEngagementActivity(
  query: RangeQuery & { limit?: number },
): Promise<EngagementActivityResponse> {
  const params = new URLSearchParams({ range: query.range })
  if (query.limit) params.set('limit', String(query.limit))
  return get<EngagementActivityResponse>(`${ENDPOINTS.engagementActivity}?${params.toString()}`)
}

export async function createEngagementEvent(payload: EngagementEventCreateRequest): Promise<void> {
  await post<{ ok: boolean }>(ENDPOINTS.engagementEvents, payload)
}

export function trackEngagementEvent(payload: EngagementEventCreateRequest): void {
  void createEngagementEvent(payload).catch(() => {
    // Best-effort telemetry; never interrupt UX on analytics failure.
  })
}

export function trackResultOpen(
  input: ResultOpenTrackInput,
  metadata: Record<string, unknown> = {},
): void {
  const resultKey = normalizeResultKey(input)
  if (!resultKey) return

  const normalizedUrl = normalizeResultUrl(input.url)
  let normalizedSource = normalizeResultSource(input.source)
  if (!normalizedSource) {
    normalizedSource = inferSourceFromUrl(normalizedUrl)
  }
  const rawResultId = coerceText(input.source_id) || coerceText(input.id)

  const payloadMetadata: Record<string, unknown> = {
    ...metadata,
    result_key: resultKey,
  }
  if (normalizedSource) {
    payloadMetadata.result_source = normalizedSource
    if (!payloadMetadata.source) {
      payloadMetadata.source = normalizedSource
    }
  }
  if (rawResultId) payloadMetadata.result_id = rawResultId
  if (normalizedUrl) payloadMetadata.result_url = normalizedUrl

  trackEngagementEvent({
    event_name: 'ui.open_result',
    source: 'web',
    platform: 'web',
    entity_type: 'result',
    entity_id: (rawResultId || resultKey).slice(0, 120),
    metadata: payloadMetadata,
  })
}
