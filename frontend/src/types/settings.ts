export type SettingsSectionKey =
  | 'general'
  | 'account'
  | 'privacy'
  | 'billing'
  | 'usage'
  | 'capabilities'
  | 'connectors'
  | 'claude-code'

export interface SettingsNavItem {
  key: SettingsSectionKey
  label: string
  to: string
}

export interface SettingsProfile {
  fullName: string
  preferredName: string
  workFunction: string
  avatar: string | null
}

export interface SettingsPrivacy {
  sharedChats: 'private' | 'team'
  locationMetadataEnabled: boolean
  improveModelEnabled: boolean
}

export interface SettingsCapabilities {
  realtimeSuggestionsEnabled: boolean
  autoSummariesEnabled: boolean
  smartDigestEnabled: boolean
}

export interface AccountSession {
  id: string
  label: string
  lastActive: string
  location: string
  current: boolean
  createdAt?: string
  lastSeenAt?: string
}

export interface SettingsConnector {
  id: string
  name: string
  description: string
  connected: boolean
  actionLabel: string
  actionUrl: string | null
  source: 'channel' | 'app'
}
