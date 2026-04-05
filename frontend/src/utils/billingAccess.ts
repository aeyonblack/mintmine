export const BILLING_INTERRUPT_EVENT = 'mintmine:billing-interrupt'

const BILLING_ERROR_CODES = new Set([
  'BILLING_REQUIRED',
  'FEATURE_NOT_AVAILABLE',
  'QUOTA_EXCEEDED',
])

export interface BillingInterruptDetail {
  code: string
  message: string
  details?: Record<string, unknown>
  requestPath?: string
  status?: number
}

export function sanitizeInternalPath(value: unknown): string | null {
  if (typeof value !== 'string') return null
  const trimmed = value.trim()
  if (!trimmed.startsWith('/')) return null
  if (trimmed.startsWith('//')) return null
  if (trimmed.includes('://')) return null
  return trimmed
}

export function isBillingErrorCode(code: unknown): boolean {
  return typeof code === 'string' && BILLING_ERROR_CODES.has(code)
}

export function shouldTrackPageViewForRoute(path: string, billingGateRequired: boolean): boolean {
  if (billingGateRequired) return false
  return path.startsWith('/home') || path.startsWith('/settings')
}

export function buildLoginWithNext(nextPath: string): string {
  const params = new URLSearchParams({ next: nextPath })
  return `/login?${params.toString()}`
}

export function buildUpgradePath(options: {
  nextPath?: string | null
  plan?: string | null
  reason?: string | null
  intent?: string | null
  metricKey?: string | null
  used?: string | number | null
  limit?: string | number | null
  period?: string | null
  view?: 'plans' | 'review'
  checkout?: 'start' | 'success' | 'cancelled' | null
} = {}): string {
  const params = new URLSearchParams()

  const nextPath = sanitizeInternalPath(options.nextPath)
  if (nextPath) params.set('next', nextPath)
  if (options.plan) params.set('plan', options.plan)
  if (options.reason) params.set('reason', options.reason)
  if (options.intent) params.set('intent', options.intent)
  if (options.metricKey) params.set('metric_key', options.metricKey)
  if (options.used !== null && options.used !== undefined) params.set('used', String(options.used))
  if (options.limit !== null && options.limit !== undefined) params.set('limit', String(options.limit))
  if (options.period) params.set('period', options.period)
  if (options.checkout) params.set('checkout', options.checkout)

  const query = params.toString()
  const basePath = options.view === 'review' ? '/upgrade/review' : '/upgrade'
  return query ? `${basePath}?${query}` : basePath
}

export function buildSettingsBillingPath(options: {
  view?: 'summary' | 'overview' | 'review'
  nextPath?: string | null
  plan?: string | null
  reason?: string | null
  intent?: string | null
  metricKey?: string | null
  used?: string | number | null
  limit?: string | number | null
  period?: string | null
  checkout?: 'start' | 'success' | 'cancelled' | null
} = {}): string {
  const params = new URLSearchParams()

  const nextPath = sanitizeInternalPath(options.nextPath)
  if (nextPath) params.set('next', nextPath)
  if (options.plan) params.set('plan', options.plan)
  if (options.reason) params.set('reason', options.reason)
  if (options.intent) params.set('intent', options.intent)
  if (options.metricKey) params.set('metric_key', options.metricKey)
  if (options.used !== null && options.used !== undefined) params.set('used', String(options.used))
  if (options.limit !== null && options.limit !== undefined) params.set('limit', String(options.limit))
  if (options.period) params.set('period', options.period)
  if (options.checkout) params.set('checkout', options.checkout)

  const view = options.view === 'review' ? 'review' : 'summary'
  const basePath = view === 'review' ? '/settings/billing/review' : '/settings/billing'
  const query = params.toString()
  return query ? `${basePath}?${query}` : basePath
}

function inferIntentFromRequestPath(path: string | undefined): string | null {
  if (!path) return null
  if (path.startsWith('/api/search')) return 'search'
  if (path.startsWith('/api/reviews')) return 'reviews'
  if (path.startsWith('/api/alerts')) return 'alerts'
  if (path.startsWith('/api/inbox')) return 'inbox'
  if (path.startsWith('/api/engagement')) return 'engagement'
  if (path.startsWith('/api/apps/search')) return 'reviews'
  return null
}

export function buildUpgradePathFromInterrupt(
  detail: BillingInterruptDetail,
  currentPath: string,
): string {
  const details = detail.details ?? {}
  const requiredPlan =
    typeof details.required_plan === 'string'
      ? details.required_plan
      : typeof details.plan_slug === 'string'
        ? details.plan_slug
        : null

  return buildUpgradePath({
    nextPath: currentPath,
    plan: requiredPlan,
    reason: detail.code.toLowerCase(),
    intent: inferIntentFromRequestPath(detail.requestPath),
    metricKey: typeof details.metric_key === 'string' ? details.metric_key : null,
    used:
      typeof details.used === 'number' || typeof details.used === 'string'
        ? details.used
        : null,
    limit:
      typeof details.limit === 'number' || typeof details.limit === 'string'
        ? details.limit
        : null,
  })
}

export function shouldHandleBillingInterrupt(currentPath: string): boolean {
  return !currentPath.startsWith('/upgrade') && !currentPath.startsWith('/settings/billing')
}

export function dispatchBillingInterrupt(detail: BillingInterruptDetail): void {
  if (typeof window === 'undefined') return
  window.dispatchEvent(
    new CustomEvent<BillingInterruptDetail>(BILLING_INTERRUPT_EVENT, {
      detail,
    }),
  )
}
