import { describe, expect, it } from 'vitest'
import {
  buildSettingsBillingPath,
  buildLoginWithNext,
  buildUpgradePath,
  buildUpgradePathFromInterrupt,
  isBillingErrorCode,
  sanitizeInternalPath,
  shouldHandleBillingInterrupt,
  shouldTrackPageViewForRoute,
} from '@/utils/billingAccess'

describe('billingAccess', () => {
  it('sanitizes internal paths and rejects external targets', () => {
    expect(sanitizeInternalPath('/home/search')).toBe('/home/search')
    expect(sanitizeInternalPath('/upgrade?plan=pro')).toBe('/upgrade?plan=pro')
    expect(sanitizeInternalPath('https://example.com')).toBeNull()
    expect(sanitizeInternalPath('//example.com')).toBeNull()
  })

  it('builds upgrade and login paths', () => {
    expect(
      buildUpgradePath({
        plan: 'pro',
        nextPath: '/home/engagement',
        checkout: 'start',
      }),
    ).toBe('/upgrade?next=%2Fapp%2Fengagement&plan=pro&checkout=start')
    expect(
      buildUpgradePath({
        view: 'review',
        plan: 'builder',
        period: 'year',
      }),
    ).toBe('/upgrade/review?plan=builder&period=year')
    expect(
      buildSettingsBillingPath({
        view: 'review',
        plan: 'pro',
        period: 'month',
      }),
    ).toBe('/settings/billing/review?plan=pro&period=month')
    expect(buildLoginWithNext('/upgrade?plan=builder&checkout=start')).toBe(
      '/login?next=%2Fupgrade%3Fplan%3Dbuilder%26checkout%3Dstart',
    )
  })

  it('builds upgrade redirects from billing interrupts', () => {
    expect(
      buildUpgradePathFromInterrupt(
        {
          code: 'FEATURE_NOT_AVAILABLE',
          message: 'Needs Pro',
          requestPath: '/api/alerts',
          details: { required_plan: 'pro' },
        },
        '/home/alerts',
      ),
    ).toBe('/upgrade?next=%2Fapp%2Falerts&plan=pro&reason=feature_not_available&intent=alerts')

    expect(
      buildUpgradePathFromInterrupt(
        {
          code: 'QUOTA_EXCEEDED',
          message: 'Search quota exhausted',
          requestPath: '/api/search',
          details: {
            required_plan: 'pro',
            metric_key: 'search_requests',
            used: 100,
            limit: 100,
          },
        },
        '/home/search',
      ),
    ).toBe(
      '/upgrade?next=%2Fapp%2Fsearch&plan=pro&reason=quota_exceeded&intent=search&metric_key=search_requests&used=100&limit=100',
    )
  })

  it('identifies billing errors and safe redirect surfaces', () => {
    expect(isBillingErrorCode('BILLING_REQUIRED')).toBe(true)
    expect(isBillingErrorCode('HTTP_500')).toBe(false)

    expect(shouldTrackPageViewForRoute('/home/search', false)).toBe(true)
    expect(shouldTrackPageViewForRoute('/settings/billing', false)).toBe(true)
    expect(shouldTrackPageViewForRoute('/settings/billing', true)).toBe(false)

    expect(shouldHandleBillingInterrupt('/home/search')).toBe(true)
    expect(shouldHandleBillingInterrupt('/upgrade')).toBe(false)
    expect(shouldHandleBillingInterrupt('/settings/billing')).toBe(false)
  })
})
