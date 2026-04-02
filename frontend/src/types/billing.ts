export type BillingPlanSlug = 'builder' | 'pro'

export type BillingSubscriptionStatus =
  | 'none'
  | 'active'
  | 'past_due'
  | 'cancelled'
  | 'expired'
  | string

export interface BillingPlanLimits {
  search_units_per_period: number
  active_alerts: number
  alert_runs_per_period: number
  max_limit_per_source: number
  history_retention_days: number
}

export interface BillingPlanFeatures {
  realtime_alerts: boolean
  review_mining: boolean
  deep_search: boolean
  advanced_sources: boolean
}

export interface BillingPlan {
  slug: BillingPlanSlug | string
  display_name: string
  price_cents: number
  yearly_price_cents: number
  yearly_discount_percent: number
  billing_interval: string
  monthly_checkout_available: boolean
  yearly_checkout_available: boolean
  sources: string[]
  search_modes: string[]
  search_time_ranges: string[]
  search_result_limits: number[]
  realtime_interval_minutes: number[]
  delivery_channels: string[]
  limits: BillingPlanLimits
  features: BillingPlanFeatures
  current: boolean
}

export interface BillingSummary {
  plan_slug: BillingPlanSlug | null
  subscription_status: BillingSubscriptionStatus
  provider_status: string | null
  billing_gate_required: boolean
  trial_eligible: boolean
  cancel_at_period_end: boolean
  current_period_start: string | null
  current_period_end: string | null
  trial_ends_at: string | null
  ended_at: string | null
  customer_portal_available: boolean
  current_plan: BillingPlan | null
  available_plans: BillingPlan[]
}

export interface BillingInvoice {
  id: string
  currency: string
  subtotal_cents: number
  total_cents: number
  status: string
  invoice_url: string | null
  due_at: string | null
  paid_at: string | null
  created_at: string
}

export interface BillingUsageMetric {
  metric_key: 'search_requests' | 'alert_runs' | 'active_alerts' | string
  used: number
  limit: number
  remaining: number
}

export interface BillingUsage {
  plan_slug: BillingPlanSlug | null
  period_start: string | null
  period_end: string | null
  metrics: BillingUsageMetric[]
}

export interface BillingCheckoutRequest {
  plan_slug: BillingPlanSlug | string
  billing_period?: 'month' | 'year'
  success_path?: string
  cancel_path?: string
}

export interface BillingCheckoutResponse {
  checkout_url: string
}

export interface BillingPortalResponse {
  url: string
}
