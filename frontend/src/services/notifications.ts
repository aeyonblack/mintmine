/**
 * Notifications Service
 *
 * Fetches channel connection status.
 */
import { get } from './api'

export interface ChannelStatusResponse {
  telegram: {
    connected: boolean
    connect_url?: string | null
  }
  whatsapp: {
    connected: boolean
    connect_url?: string | null
  }
  slack?: {
    connected: boolean
    connect_url?: string | null
  }
  discord?: {
    connected: boolean
    connect_url?: string | null
    guild_id?: string | null
    guild_name?: string | null
    channel_id?: string | null
    channel_name?: string | null
  }
}

export async function getChannelStatus(): Promise<ChannelStatusResponse> {
  return get<ChannelStatusResponse>('/api/notifications/status')
}
