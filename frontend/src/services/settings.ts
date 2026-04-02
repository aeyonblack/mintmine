import { getChannelStatus } from '@/services/notifications'
import type { SettingsConnector } from '@/types/settings'

const APP_CONNECTORS: SettingsConnector[] = [
  {
    id: 'google-drive',
    name: 'Google Drive',
    description: 'Reference docs and notes while researching.',
    connected: false,
    actionLabel: 'Connect',
    actionUrl: '#',
    source: 'app',
  },
  {
    id: 'gmail',
    name: 'Gmail',
    description: 'Pull customer email context into your workflows.',
    connected: false,
    actionLabel: 'Connect',
    actionUrl: '#',
    source: 'app',
  },
  {
    id: 'google-calendar',
    name: 'Google Calendar',
    description: 'Tie alert workflows to upcoming launches and deadlines.',
    connected: false,
    actionLabel: 'Connect',
    actionUrl: '#',
    source: 'app',
  },
  {
    id: 'github',
    name: 'GitHub',
    description: 'Track repositories and engineering activity signals.',
    connected: false,
    actionLabel: 'Connect',
    actionUrl: '#',
    source: 'app',
  },
]

export async function listSettingsConnectors(): Promise<SettingsConnector[]> {
  const status = await getChannelStatus().catch(() => null)

  const channelConnectors: SettingsConnector[] = [
    {
      id: 'telegram',
      name: 'Telegram',
      description: 'Receive alerts and run workflows inside Telegram.',
      connected: status?.telegram.connected ?? false,
      actionLabel: status?.telegram.connected ? 'Manage' : 'Connect',
      actionUrl: status?.telegram.connect_url ?? null,
      source: 'channel',
    },
    {
      id: 'slack',
      name: 'Slack',
      description: 'Deliver alerts into your Slack channels.',
      connected: status?.slack?.connected ?? false,
      actionLabel: status?.slack?.connected ? 'Manage' : 'Connect',
      actionUrl: status?.slack?.connect_url ?? null,
      source: 'channel',
    },
    {
      id: 'discord',
      name: 'Discord',
      description: 'Run searches and receive alerts in Discord.',
      connected: status?.discord?.connected ?? false,
      actionLabel: status?.discord?.connected ? 'Manage' : 'Connect',
      actionUrl: status?.discord?.connect_url ?? null,
      source: 'channel',
    },
  ]

  return [...channelConnectors, ...APP_CONNECTORS]
}
