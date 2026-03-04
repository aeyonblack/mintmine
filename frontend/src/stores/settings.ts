import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type {
  AccountSession,
  BillingInvoice,
  BillingPlan,
  SettingsCapabilities,
  SettingsConnector,
  SettingsPrivacy,
} from '@/types/settings'
import { listAuthSessions } from '@/services/auth'
import { getBillingPlan, listBillingInvoices, listSettingsConnectors } from '@/services/settings'

const SETTINGS_STORAGE_KEY = 'mintmine-settings-state'

const DEFAULT_PRIVACY: SettingsPrivacy = {
  sharedChats: 'private',
  locationMetadataEnabled: true,
  improveModelEnabled: true,
}

const DEFAULT_CAPABILITIES: SettingsCapabilities = {
  realtimeSuggestionsEnabled: true,
  autoSummariesEnabled: false,
  smartDigestEnabled: true,
}

type PersistedSettingsState = {
  privacy: SettingsPrivacy
  capabilities: SettingsCapabilities
}

function loadPersistedState(): PersistedSettingsState | null {
  const raw = localStorage.getItem(SETTINGS_STORAGE_KEY)
  if (!raw) return null

  try {
    return JSON.parse(raw) as PersistedSettingsState
  } catch {
    return null
  }
}

function formatRelativeTime(iso: string): string {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return 'Unknown'

  const deltaMs = Date.now() - date.getTime()
  if (deltaMs < 0) return 'Just now'

  const deltaMinutes = Math.floor(deltaMs / 60_000)
  if (deltaMinutes <= 1) return 'Active now'
  if (deltaMinutes < 60) return `${deltaMinutes}m ago`

  const deltaHours = Math.floor(deltaMinutes / 60)
  if (deltaHours < 24) return `${deltaHours}h ago`

  const deltaDays = Math.floor(deltaHours / 24)
  if (deltaDays < 7) return `${deltaDays}d ago`

  return date.toLocaleDateString()
}

export const useSettingsStore = defineStore('settings', () => {
  const privacy = ref<SettingsPrivacy>({ ...DEFAULT_PRIVACY })
  const capabilities = ref<SettingsCapabilities>({ ...DEFAULT_CAPABILITIES })

  const accountSessions = ref<AccountSession[]>([])
  const accountSessionsLoading = ref(false)
  const accountSessionsError = ref<string | null>(null)

  const plan = ref<BillingPlan | null>(null)
  const invoices = ref<BillingInvoice[]>([])

  const connectors = ref<SettingsConnector[]>([])
  const connectorsLoading = ref(false)
  const connectorsError = ref<string | null>(null)

  const initialized = ref(false)
  const billingLoading = ref(false)

  function persist() {
    const payload: PersistedSettingsState = {
      privacy: privacy.value,
      capabilities: capabilities.value,
    }
    localStorage.setItem(SETTINGS_STORAGE_KEY, JSON.stringify(payload))
  }

  function updatePrivacy(next: SettingsPrivacy) {
    privacy.value = { ...next }
    persist()
  }

  function updateCapabilities(next: SettingsCapabilities) {
    capabilities.value = { ...next }
    persist()
  }

  async function refreshAccountSessions() {
    accountSessionsLoading.value = true
    accountSessionsError.value = null
    try {
      const sessions = await listAuthSessions()
      accountSessions.value = sessions.map((session) => ({
        id: session.id,
        label: session.label,
        location: session.location,
        lastActive: formatRelativeTime(session.last_seen_at),
        current: session.current,
        createdAt: session.created_at,
        lastSeenAt: session.last_seen_at,
      }))
    } catch (error: unknown) {
      accountSessionsError.value =
        error instanceof Error ? error.message : 'Unable to load sessions right now'
      accountSessions.value = []
    } finally {
      accountSessionsLoading.value = false
    }
  }

  async function refreshConnectors() {
    connectorsLoading.value = true
    connectorsError.value = null
    try {
      connectors.value = await listSettingsConnectors()
    } catch (error: unknown) {
      connectorsError.value =
        error instanceof Error ? error.message : 'Unable to load connectors right now'
    } finally {
      connectorsLoading.value = false
    }
  }

  async function refreshBilling() {
    billingLoading.value = true
    try {
      const [planData, invoiceData] = await Promise.all([getBillingPlan(), listBillingInvoices()])
      plan.value = planData
      invoices.value = invoiceData
    } finally {
      billingLoading.value = false
    }
  }

  async function initialize() {
    if (initialized.value) return

    const persisted = loadPersistedState()
    if (persisted) {
      privacy.value = { ...DEFAULT_PRIVACY, ...persisted.privacy }
      capabilities.value = { ...DEFAULT_CAPABILITIES, ...persisted.capabilities }
    }

    await Promise.all([refreshConnectors(), refreshBilling(), refreshAccountSessions()])
    initialized.value = true
  }

  const activeConnectorCount = computed(() => connectors.value.filter((item) => item.connected).length)

  return {
    privacy,
    capabilities,
    accountSessions,
    accountSessionsLoading,
    accountSessionsError,
    plan,
    invoices,
    connectors,
    connectorsLoading,
    connectorsError,
    billingLoading,
    activeConnectorCount,
    updatePrivacy,
    updateCapabilities,
    refreshAccountSessions,
    refreshConnectors,
    refreshBilling,
    initialize,
  }
})
