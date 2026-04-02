import { get, post } from '@/services/api'
import type {
  BillingCheckoutRequest,
  BillingCheckoutResponse,
  BillingInvoice,
  BillingPortalResponse,
  BillingSummary,
  BillingUsage,
} from '@/types/billing'

export function getBillingSummary(): Promise<BillingSummary> {
  return get<BillingSummary>('/api/billing/summary')
}

export function listBillingInvoices(): Promise<BillingInvoice[]> {
  return get<BillingInvoice[]>('/api/billing/invoices')
}

export function getBillingUsage(): Promise<BillingUsage> {
  return get<BillingUsage>('/api/usage')
}

export function createBillingCheckout(
  payload: BillingCheckoutRequest,
): Promise<BillingCheckoutResponse> {
  return post<BillingCheckoutResponse>('/api/billing/checkout', payload)
}

export function createBillingPortal(): Promise<BillingPortalResponse> {
  return post<BillingPortalResponse>('/api/billing/portal', {})
}
