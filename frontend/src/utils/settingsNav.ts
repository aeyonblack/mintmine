import type { SettingsNavItem } from '@/types/settings'

export const SETTINGS_NAV_ITEMS: SettingsNavItem[] = [
  { key: 'general', label: 'General', to: '/settings/general' },
  { key: 'account', label: 'Account', to: '/settings/account' },
  { key: 'privacy', label: 'Privacy', to: '/settings/privacy' },
  { key: 'billing', label: 'Billing', to: '/settings/billing' },
  { key: 'connectors', label: 'Connectors', to: '/settings/connectors' },
]
