export type InboxNotificationStatus = 'unread' | 'read'

export interface InboxNotification {
  id: string
  user_id: string
  type: string
  title: string
  message: string
  status: InboxNotificationStatus
  read_at: string | null
  action_url: string | null
  action_label: string | null
  metadata: Record<string, unknown>
  dedupe_key: string | null
  created_at: string
  updated_at: string
}

export interface InboxUnreadCountResponse {
  unread_count: number
}

export interface InboxCountResponse {
  count: number
}

export interface InboxMarkReadResponse {
  ok: boolean
  notification: InboxNotification | null
}

export interface InboxMarkAllReadResponse {
  ok: boolean
  updated_count: number
}

export interface InboxDeleteResponse {
  ok: boolean
}

export interface InboxDeleteAllResponse {
  ok: boolean
  deleted_count: number
}
