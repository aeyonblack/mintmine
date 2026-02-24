import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type {
  AccountSession,
  BillingInvoice,
  BillingPlan,
  SettingsCapabilities,
  SettingsConnector,
  SettingsPrivacy,
  SettingsProfile,
} from '@/types/settings'
import { getBillingPlan, listBillingInvoices, listSettingsConnectors } from '@/services/settings'

const SETTINGS_STORAGE_KEY = 'mintmine-settings-state'

const DEFAULT_PROFILE: SettingsProfile = {
  fullName: 'Tanyaradzwa Masvita',
  preferredName: 'Tanya',
  workFunction: '',
  personalPreferences: '',
  avatar: null,
}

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

const DEFAULT_SESSIONS: AccountSession[] = [
  {
    id: 'session_current',
    label: 'Current browser',
    location: 'Harare, Zimbabwe',
    lastActive: 'Active now',
    current: true,
  },
  {
    id: 'session_mobile',
    label: 'Mobile Safari',
    location: 'Johannesburg, South Africa',
    lastActive: '2 days ago',
    current: false,
  },
]

type PersistedSettingsState = {
  profile: SettingsProfile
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

export const useSettingsStore = defineStore('settings', () => {
  const profile = ref<SettingsProfile>({ ...DEFAULT_PROFILE })
  const privacy = ref<SettingsPrivacy>({ ...DEFAULT_PRIVACY })
  const capabilities = ref<SettingsCapabilities>({ ...DEFAULT_CAPABILITIES })

  const accountOrganizationId = ref('4b618f3c-2a31-4d4b-a2d4-f5367f43cafc')
  const accountSessions = ref<AccountSession[]>(DEFAULT_SESSIONS)

  const plan = ref<BillingPlan | null>(null)
  const invoices = ref<BillingInvoice[]>([])

  const connectors = ref<SettingsConnector[]>([])
  const connectorsLoading = ref(false)
  const connectorsError = ref<string | null>(null)

  const initialized = ref(false)
  const billingLoading = ref(false)

  function persist() {
    const payload: PersistedSettingsState = {
      profile: profile.value,
      privacy: privacy.value,
      capabilities: capabilities.value,
    }
    localStorage.setItem(SETTINGS_STORAGE_KEY, JSON.stringify(payload))
  }

  function updateProfile(next: SettingsProfile) {
    profile.value = { ...next }
    persist()
  }

  function updatePrivacy(next: SettingsPrivacy) {
    privacy.value = { ...next }
    persist()
  }

  function updateCapabilities(next: SettingsCapabilities) {
    capabilities.value = { ...next }
    persist()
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
      profile.value = { ...DEFAULT_PROFILE, ...persisted.profile }
      privacy.value = { ...DEFAULT_PRIVACY, ...persisted.privacy }
      capabilities.value = { ...DEFAULT_CAPABILITIES, ...persisted.capabilities }
    }

    await Promise.all([refreshConnectors(), refreshBilling()])
    initialized.value = true
  }

  const activeConnectorCount = computed(() => connectors.value.filter((item) => item.connected).length)

  return {
    profile,
    privacy,
    capabilities,
    accountOrganizationId,
    accountSessions,
    plan,
    invoices,
    connectors,
    connectorsLoading,
    connectorsError,
    billingLoading,
    activeConnectorCount,
    updateProfile,
    updatePrivacy,
    updateCapabilities,
    refreshConnectors,
    refreshBilling,
    initialize,
  }
})
