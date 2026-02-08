import { del, get, post } from './api'
import type {
  InboxCountResponse,
  InboxMarkAllReadResponse,
  InboxMarkReadResponse,
  InboxNotification,
  InboxUnreadCountResponse,
} from '@/types/inbox'

export interface ListInboxParams {
  status?: 'all' | 'unread' | 'read'
  type?: string
  limit?: number
  offset?: number
}

export async function listInboxNotifications(params: ListInboxParams = {}): Promise<InboxNotification[]> {
  const search = new URLSearchParams()

  if (params.status) search.set('status', params.status)
  if (params.type) search.set('type', params.type)
  if (params.limit != null) search.set('limit', String(params.limit))
  if (params.offset != null) search.set('offset', String(params.offset))

  const query = search.toString()
  const path = query ? `/api/inbox?${query}` : '/api/inbox'
  return get<InboxNotification[]>(path)
}

export async function getInboxUnreadCount(): Promise<InboxUnreadCountResponse> {
  return get<InboxUnreadCountResponse>('/api/inbox/unread-count')
}

export async function getInboxCount(params: ListInboxParams = {}): Promise<InboxCountResponse> {
  const search = new URLSearchParams()

  if (params.status) search.set('status', params.status)
  if (params.type) search.set('type', params.type)

  const query = search.toString()
  const path = query ? `/api/inbox/count?${query}` : '/api/inbox/count'
  return get<InboxCountResponse>(path)
}

export async function markInboxNotificationRead(
  notificationId: string,
): Promise<InboxMarkReadResponse> {
  return post<InboxMarkReadResponse>(`/api/inbox/${notificationId}/read`, {})
}

export async function markAllInboxNotificationsRead(): Promise<InboxMarkAllReadResponse> {
  return post<InboxMarkAllReadResponse>('/api/inbox/read-all', {})
}

export async function deleteInboxNotification(notificationId: string): Promise<void> {
  return del(`/api/inbox/${notificationId}`)
}

export async function clearInboxNotifications(): Promise<void> {
  return del('/api/inbox')
}
