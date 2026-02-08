import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { InboxNotification } from '@/types/inbox'
import {
  clearInboxNotifications,
  deleteInboxNotification,
  getInboxCount,
  getInboxUnreadCount,
  listInboxNotifications,
  markAllInboxNotificationsRead,
  markInboxNotificationRead,
} from '@/services/inbox'

const DEFAULT_POLL_INTERVAL_MS = 30000

export const useInboxStore = defineStore('inbox', () => {
  const notifications = ref<InboxNotification[]>([])
  const totalCount = ref(0)
  const unreadCount = ref(0)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const filterStatus = ref<'all' | 'unread'>('all')
  const filterType = ref<string | null>(null)

  const pollIntervalMs = ref(DEFAULT_POLL_INTERVAL_MS)
  const pollTimer = ref<number | null>(null)

  async function fetchNotifications(options?: {
    status?: 'all' | 'unread' | 'read'
    type?: string | null
    limit?: number
    offset?: number
  }) {
    loading.value = true
    error.value = null

    try {
      const status = options?.status ?? filterStatus.value
      const type = options?.type ?? filterType.value ?? undefined
      notifications.value = await listInboxNotifications({
        status,
        type,
        limit: options?.limit ?? 50,
        offset: options?.offset ?? 0,
      })
    } catch (err: unknown) {
      error.value = err instanceof Error ? err.message : 'Failed to load inbox'
    } finally {
      loading.value = false
    }
  }

  async function fetchTotalCount(options?: { status?: 'all' | 'unread' | 'read'; type?: string | null }) {
    try {
      const status = options?.status ?? filterStatus.value
      const type = options?.type ?? filterType.value ?? undefined
      const response = await getInboxCount({ status, type })
      totalCount.value = response.count
    } catch (err) {
      console.error('Failed to fetch inbox total count', err)
    }
  }

  async function fetchUnreadCount() {
    try {
      const response = await getInboxUnreadCount()
      unreadCount.value = response.unread_count
    } catch (err) {
      // Keep polling resilient; don't throw.
      console.error('Failed to fetch inbox unread count', err)
    }
  }

  async function refresh(options?: {
    status?: 'all' | 'unread' | 'read'
    type?: string | null
    limit?: number
    offset?: number
  }) {
    await Promise.all([fetchNotifications(options), fetchUnreadCount(), fetchTotalCount(options)])
  }

  async function markAsRead(notificationId: string) {
    try {
      const response = await markInboxNotificationRead(notificationId)
      if (!response.ok) return

      const idx = notifications.value.findIndex((item) => item.id === notificationId)
      const current = idx !== -1 ? notifications.value[idx] : null
      if (current && current.status !== 'read') {
        notifications.value[idx] = {
          ...current,
          status: 'read',
          read_at: response.notification?.read_at ?? current.read_at ?? new Date().toISOString(),
        }
      }

      if (unreadCount.value > 0) unreadCount.value -= 1
    } catch (err) {
      console.error('Failed to mark inbox notification as read', err)
    }
  }

  async function markAllAsRead() {
    try {
      const response = await markAllInboxNotificationsRead()
      if (!response.ok) return 0

      const nowIso = new Date().toISOString()
      notifications.value = notifications.value.map((item) =>
        item.status === 'unread'
          ? {
              ...item,
              status: 'read',
              read_at: item.read_at || nowIso,
            }
          : item,
      )
      unreadCount.value = 0
      return response.updated_count
    } catch (err) {
      console.error('Failed to mark all inbox notifications as read', err)
      return 0
    }
  }

  async function removeNotification(notificationId: string) {
    try {
      await deleteInboxNotification(notificationId)

      const idx = notifications.value.findIndex((item) => item.id === notificationId)
      if (idx !== -1) {
        const notification = notifications.value[idx]
        const wasUnread = notification?.status === 'unread'
        notifications.value.splice(idx, 1)
        if (wasUnread && unreadCount.value > 0) unreadCount.value -= 1
      }

      if (totalCount.value > 0) totalCount.value -= 1
      return true
    } catch (err) {
      console.error('Failed to delete inbox notification', err)
      return false
    }
  }

  async function clearAll() {
    try {
      const removedCount = totalCount.value
      await clearInboxNotifications()
      notifications.value = []
      unreadCount.value = 0
      totalCount.value = 0
      return removedCount
    } catch (err) {
      console.error('Failed to clear inbox notifications', err)
      return 0
    }
  }

  function setFilterStatus(status: 'all' | 'unread') {
    filterStatus.value = status
  }

  function setFilterType(type: string | null) {
    filterType.value = type
  }

  function startPolling() {
    if (pollTimer.value !== null) return

    void fetchUnreadCount()
    pollTimer.value = window.setInterval(() => {
      void fetchUnreadCount()
    }, pollIntervalMs.value)
  }

  function stopPolling() {
    if (pollTimer.value === null) return
    window.clearInterval(pollTimer.value)
    pollTimer.value = null
  }

  return {
    notifications,
    totalCount,
    unreadCount,
    loading,
    error,
    filterStatus,
    filterType,
    fetchNotifications,
    fetchTotalCount,
    fetchUnreadCount,
    refresh,
    markAsRead,
    markAllAsRead,
    removeNotification,
    clearAll,
    setFilterStatus,
    setFilterType,
    startPolling,
    stopPolling,
  }
})
