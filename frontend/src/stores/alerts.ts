/**
 * Alerts Store
 *
 * Manages the alerts list and single-alert detail state, backed by the REST API.
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Alert, AlertCreate, AlertRun, AlertUpdate } from '@/types/alert'
import { isApiError } from '@/types/api'
import * as alertsApi from '@/services/alerts'

export const useAlertsStore = defineStore('alerts', () => {
  // ── State ─────────────────────────────────────────────────────────────────
  const alerts = ref<Alert[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  // Single alert + its runs (used by AlertDetailView)
  const currentAlert = ref<Alert | null>(null)
  const currentRuns = ref<AlertRun[]>([])
  const detailLoading = ref(false)

  // ── Actions ───────────────────────────────────────────────────────────────

  async function fetchAlerts() {
    loading.value = true
    error.value = null
    try {
      alerts.value = await alertsApi.listAlerts()
    } catch (e: unknown) {
      error.value = isApiError(e) ? e.message : 'Failed to load alerts'
    } finally {
      loading.value = false
    }
  }

  async function fetchAlert(alertId: string) {
    // Only show the loading skeleton when switching to a *different* alert.
    // If we already have this alert's data (e.g. navigating back from run detail)
    // keep it visible and let the refetch update it in the background.
    if (currentAlert.value?.id !== alertId) {
      detailLoading.value = true
    }
    error.value = null
    try {
      const [alert, runs] = await Promise.all([
        alertsApi.getAlert(alertId),
        alertsApi.getAlertRuns(alertId),
      ])
      currentAlert.value = alert
      currentRuns.value = runs
    } catch (e: unknown) {
      error.value = isApiError(e) ? e.message : 'Failed to load alert'
    } finally {
      detailLoading.value = false
    }
  }

  async function fetchAllRuns() {
    detailLoading.value = true
    currentAlert.value = null
    error.value = null
    try {
      currentRuns.value = await alertsApi.getAllRuns()
    } catch (e: unknown) {
      error.value = isApiError(e) ? e.message : 'Failed to load runs'
    } finally {
      detailLoading.value = false
    }
  }

  async function create(payload: AlertCreate): Promise<Alert> {
    const alert = await alertsApi.createAlert(payload)
    alerts.value.unshift(alert)
    return alert
  }

  async function update(alertId: string, payload: AlertUpdate): Promise<Alert> {
    const updated = await alertsApi.updateAlert(alertId, payload)
    // Patch in-place in the list
    const idx = alerts.value.findIndex((a) => a.id === alertId)
    if (idx !== -1) alerts.value[idx] = updated
    if (currentAlert.value?.id === alertId) currentAlert.value = updated
    return updated
  }

  async function remove(alertId: string): Promise<void> {
    await alertsApi.deleteAlert(alertId)
    alerts.value = alerts.value.filter((a) => a.id !== alertId)
    if (currentAlert.value?.id === alertId) currentAlert.value = null
  }

  async function test(alertId: string) {
    return alertsApi.testAlert(alertId)
  }

  async function clearHistory(alertId: string, period: string): Promise<void> {
    await alertsApi.clearRunHistory(alertId, period)
    // Remove cleared runs from local state (started_at older than cutoff)
    const cutoff = new Date()
    const days = { '7d': 7, '30d': 30, '90d': 90 }[period] ?? 30
    cutoff.setDate(cutoff.getDate() - days)
    currentRuns.value = currentRuns.value.filter(
      (r) => new Date(r.started_at) > cutoff,
    )
  }

  return {
    // State
    alerts,
    loading,
    error,
    currentAlert,
    currentRuns,
    detailLoading,
    // Actions
    fetchAlerts,
    fetchAlert,
    fetchAllRuns,
    create,
    update,
    remove,
    test,
    clearHistory,
  }
})
