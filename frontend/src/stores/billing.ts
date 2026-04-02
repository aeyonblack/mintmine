import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { ApiError } from '@/types/api'
import { createApiError, isApiError } from '@/types/api'
import type {
  BillingCheckoutRequest,
  BillingInvoice,
  BillingPlan,
  BillingSummary,
  BillingUsage,
} from '@/types/billing'
import {
  createBillingCheckout,
  createBillingPortal,
  getBillingSummary,
  getBillingUsage,
  listBillingInvoices,
} from '@/services/billing'

function normalizeApiError(error: unknown, fallbackMessage: string): ApiError {
  if (isApiError(error)) return error
  if (error instanceof Error) {
    return createApiError('UNKNOWN_ERROR', error.message || fallbackMessage)
  }
  return createApiError('UNKNOWN_ERROR', fallbackMessage)
}

export const useBillingStore = defineStore('billing', () => {
  const summary = ref<BillingSummary | null>(null)
  const invoices = ref<BillingInvoice[]>([])
  const usage = ref<BillingUsage | null>(null)

  const summaryLoading = ref(false)
  const invoicesLoading = ref(false)
  const usageLoading = ref(false)
  const checkoutLoading = ref(false)
  const portalLoading = ref(false)

  const summaryError = ref<ApiError | null>(null)
  const invoicesError = ref<ApiError | null>(null)
  const usageError = ref<ApiError | null>(null)

  const currentPlan = computed<BillingPlan | null>(() => {
    if (summary.value?.current_plan) return summary.value.current_plan
    return summary.value?.available_plans.find((plan) => plan.current) ?? null
  })

  const availablePlans = computed(() => summary.value?.available_plans ?? [])

  async function refreshSummary() {
    summaryLoading.value = true
    summaryError.value = null
    try {
      summary.value = await getBillingSummary()
    } catch (error) {
      summaryError.value = normalizeApiError(error, 'Unable to load billing summary.')
      throw error
    } finally {
      summaryLoading.value = false
    }
  }

  async function refreshInvoices() {
    invoicesLoading.value = true
    invoicesError.value = null
    try {
      invoices.value = await listBillingInvoices()
    } catch (error) {
      invoicesError.value = normalizeApiError(error, 'Unable to load billing invoices.')
      throw error
    } finally {
      invoicesLoading.value = false
    }
  }

  async function refreshUsage() {
    usageLoading.value = true
    usageError.value = null
    try {
      usage.value = await getBillingUsage()
    } catch (error) {
      usageError.value = normalizeApiError(error, 'Unable to load billing usage.')
      throw error
    } finally {
      usageLoading.value = false
    }
  }

  async function refreshAll() {
    await Promise.all([refreshSummary(), refreshInvoices(), refreshUsage()])
  }

  async function startCheckout(payload: BillingCheckoutRequest) {
    checkoutLoading.value = true
    try {
      return await createBillingCheckout(payload)
    } finally {
      checkoutLoading.value = false
    }
  }

  async function createPortalLink() {
    portalLoading.value = true
    try {
      return await createBillingPortal()
    } finally {
      portalLoading.value = false
    }
  }

  return {
    summary,
    invoices,
    usage,
    summaryLoading,
    invoicesLoading,
    usageLoading,
    checkoutLoading,
    portalLoading,
    summaryError,
    invoicesError,
    usageError,
    currentPlan,
    availablePlans,
    refreshSummary,
    refreshInvoices,
    refreshUsage,
    refreshAll,
    startCheckout,
    createPortalLink,
  }
})
