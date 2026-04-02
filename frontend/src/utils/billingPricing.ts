import type { BillingPlan } from '@/types/billing'

export type BillingPeriod = 'month' | 'year'

export function normalizeBillingPeriod(value: unknown): BillingPeriod {
  return value === 'year' ? 'year' : 'month'
}

export function reviewPriceCents(plan: BillingPlan, period: BillingPeriod): number {
  return period === 'year' ? plan.yearly_price_cents : plan.price_cents
}

export function displayPriceCents(plan: BillingPlan, period: BillingPeriod): number {
  if (period === 'month') return plan.price_cents
  return Math.round(plan.yearly_price_cents / 12)
}

export function billingNote(period: BillingPeriod): string {
  return period === 'year' ? 'billed annually' : 'billed monthly'
}

export function cadenceLabel(period: BillingPeriod): string {
  return period === 'year' ? 'USD / month' : 'USD / month'
}

export function yearlySavingsPercent(plan: BillingPlan): number {
  return plan.yearly_discount_percent
}

export function periodCheckoutAvailable(plan: BillingPlan, period: BillingPeriod): boolean {
  return period === 'year' ? plan.yearly_checkout_available : plan.monthly_checkout_available
}
