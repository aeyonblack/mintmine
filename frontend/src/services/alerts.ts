/**
 * Alerts Service
 *
 * Domain-specific API layer for alert CRUD and execution operations.
 */
import { get, post, put, del, ENDPOINTS } from './api'
import type { Alert, AlertCreate, AlertRun, AlertUpdate } from '@/types/alert'
import type { NormalizedResult } from '@/types/search'

export async function listAlerts(enabledOnly = false): Promise<Alert[]> {
  return get<Alert[]>(`${ENDPOINTS.alerts}?enabled_only=${enabledOnly}`)
}

export async function getAlert(alertId: string): Promise<Alert> {
  return get<Alert>(`${ENDPOINTS.alerts}/${alertId}`)
}

export async function createAlert(payload: AlertCreate): Promise<Alert> {
  return post<Alert>(ENDPOINTS.alerts, payload)
}

export async function updateAlert(alertId: string, payload: AlertUpdate): Promise<Alert> {
  return put<Alert>(`${ENDPOINTS.alerts}/${alertId}`, payload)
}

export async function deleteAlert(alertId: string): Promise<void> {
  return del(`${ENDPOINTS.alerts}/${alertId}`)
}

export async function testAlert(alertId: string): Promise<{ message: string; alert_id: string }> {
  return post(`${ENDPOINTS.alerts}/${alertId}/test`, {})
}

export async function getAllRuns(): Promise<AlertRun[]> {
  return get<AlertRun[]>(`${ENDPOINTS.alerts}/runs`)
}

export async function getAlertRuns(alertId: string): Promise<AlertRun[]> {
  return get<AlertRun[]>(`${ENDPOINTS.alerts}/${alertId}/runs`)
}

export async function getRunResults(alertId: string, runId: string): Promise<NormalizedResult[]> {
  return get<NormalizedResult[]>(`${ENDPOINTS.alerts}/${alertId}/runs/${runId}/results`)
}

export async function clearRunHistory(alertId: string, period: string): Promise<void> {
  return del(`${ENDPOINTS.alerts}/${alertId}/runs?period=${period}`)
}
