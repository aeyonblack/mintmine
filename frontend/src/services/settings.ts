import { getChannelStatus } from '@/services/notifications'
import type { BillingInvoice, BillingPlan, SettingsConnector } from '@/types/settings'

const MOCK_PLAN: BillingPlan = {
  name: 'MVP plan',
  subtitle: '$39/mo Growth',
  priceLabel: 'Billed monthly',
  features: [
    'Keyword alerts across Reddit, HN, and Product Hunt',
    'Delivery to Email, Telegram, Slack, and Discord',
    'On-demand /run workflows from connected channels',
    'Web inbox and engagement analytics',
    'Smart filtering and deduplication',
  ],
}

const MOCK_INVOICES: BillingInvoice[] = [
  {
    id: 'inv_2026_02_01',
    date: '2026-02-02',
    dueDate: '2026-02-16',
    total: 39.0,
    status: 'paid',
    receiptUrl: '#',
  },
  {
    id: 'inv_2026_01_01',
    date: '2026-01-12',
    dueDate: '2026-01-16',
    total: 39.0,
    status: 'paid',
    receiptUrl: '#',
  },
  {
    id: 'inv_2025_12_01',
    date: '2025-12-12',
    dueDate: '2025-12-16',
    total: 39.0,
    status: 'paid',
    receiptUrl: '#',
  },
  {
    id: 'inv_2025_11_01',
    date: '2025-11-12',
    dueDate: '2025-11-16',
    total: 39.0,
    status: 'paid',
    receiptUrl: '#',
  },
  {
    id: 'inv_2025_10_01',
    date: '2025-10-12',
    dueDate: '2025-10-16',
    total: 39.0,
    status: 'paid',
    receiptUrl: '#',
  },
  {
    id: 'inv_2025_09_01',
    date: '2025-09-12',
    dueDate: '2025-09-16',
    total: 39.0,
    status: 'paid',
    receiptUrl: '#',
  },
]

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

export async function getBillingPlan(): Promise<BillingPlan> {
  return MOCK_PLAN
}

export async function listBillingInvoices(): Promise<BillingInvoice[]> {
  return MOCK_INVOICES
}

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
    {
      id: 'whatsapp',
      name: 'WhatsApp',
      description: 'Reserved for later MVP expansion.',
      connected: status?.whatsapp.connected ?? false,
      actionLabel: status?.whatsapp.connected ? 'Manage' : 'Coming soon',
      actionUrl: status?.whatsapp.connect_url ?? null,
      source: 'channel',
    },
  ]

  return [...channelConnectors, ...APP_CONNECTORS]
}
