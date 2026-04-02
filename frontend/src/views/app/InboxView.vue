<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { Component } from 'vue'
import { useRouter } from 'vue-router'
import {
  AlertTriangle,
  Bell,
  CheckCheck,
  CheckCircle2,
  ExternalLink,
  Info,
  MoreVertical,
  Trash2,
  XCircle,
} from 'lucide-vue-next'
import AppLayout from '@/layouts/AppLayout.vue'
import FeatureAccessNotice from '@/components/billing/FeatureAccessNotice.vue'
import { useAuthStore } from '@/stores/auth'
import { useInboxStore } from '@/stores/inbox'
import type { InboxNotification } from '@/types/inbox'
import { useToast } from '@/composables/useToast'
import { trackEngagementEvent } from '@/services/engagement'

const router = useRouter()
const inboxStore = useInboxStore()
const authStore = useAuthStore()
const { success: showSuccessToast, error: showErrorToast } = useToast()
const isBillingGated = computed(() => authStore.billingGateRequired)

const notifications = computed(() => inboxStore.notifications)
const totalCount = computed(() => inboxStore.totalCount)
const unreadCount = computed(() => inboxStore.unreadCount)
const loading = computed(() => inboxStore.loading)
const statusFilter = computed(() => inboxStore.filterStatus)

const PAGE_SIZE_OPTIONS = [5, 10] as const
const itemsPerPage = ref<(typeof PAGE_SIZE_OPTIONS)[number]>(5)
const currentPage = ref(1)
const openMenuId = ref<string | null>(null)
const menuPositions = ref<Record<string, { top: number; left: number }>>({})

const totalPages = computed(() => Math.max(1, Math.ceil(totalCount.value / itemsPerPage.value)))
const pageStart = computed(() =>
  totalCount.value === 0 ? 0 : (currentPage.value - 1) * itemsPerPage.value + 1,
)
const pageEnd = computed(() => {
  if (totalCount.value === 0) return 0
  const endByPage = (currentPage.value - 1) * itemsPerPage.value + notifications.value.length
  return Math.min(endByPage, totalCount.value)
})

interface TypeVisual {
  label: string
  icon: Component
  badgeClass: string
  iconClass: string
  railClass: string
}

function getTypeVisual(type: string): TypeVisual {
  switch (type) {
    case 'alert_run_completed':
      return {
        label: 'Run complete',
        icon: CheckCircle2,
        badgeClass: 'text-violet-300 border-violet-500/35 bg-violet-500/15',
        iconClass: 'text-violet-300 bg-violet-500/15',
        railClass: 'bg-violet-400',
      }
    case 'alert_run_failed':
      return {
        label: 'Run failed',
        icon: AlertTriangle,
        badgeClass: 'text-amber-300 border-amber-500/35 bg-amber-500/15',
        iconClass: 'text-amber-300 bg-amber-500/15',
        railClass: 'bg-amber-400',
      }
    case 'delivery_failed':
      return {
        label: 'Delivery failed',
        icon: XCircle,
        badgeClass: 'text-rose-300 border-rose-500/35 bg-rose-500/15',
        iconClass: 'text-rose-300 bg-rose-500/15',
        railClass: 'bg-rose-400',
      }
    case 'channel_linked':
      return {
        label: 'Channel linked',
        icon: Info,
        badgeClass: 'text-blue-300 border-blue-500/35 bg-blue-500/15',
        iconClass: 'text-blue-300 bg-blue-500/15',
        railClass: 'bg-blue-400',
      }
    case 'channel_unlinked':
      return {
        label: 'Channel unlinked',
        icon: XCircle,
        badgeClass: 'border-strata-700/70 bg-strata-700/20 text-tertiary',
        iconClass: 'bg-strata-700/20 text-tertiary',
        railClass: 'bg-slate-400',
      }
    default:
      return {
        label: type.replace(/_/g, ' '),
        icon: Bell,
        badgeClass: 'text-tertiary border-strata-700 bg-strata-800/70',
        iconClass: 'text-tertiary bg-strata-800/80',
        railClass: 'bg-strata-600',
      }
  }
}

function formatDateTime(iso: string): string {
  const value = new Date(iso)
  return value.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function formatRelativeTime(iso: string): string {
  const now = Date.now()
  const then = new Date(iso).getTime()
  const seconds = Math.max(1, Math.floor((now - then) / 1000))

  if (seconds < 60) return 'just now'
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) return `${minutes}m ago`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours}h ago`
  const days = Math.floor(hours / 24)
  if (days < 7) return `${days}d ago`
  const weeks = Math.floor(days / 7)
  if (weeks < 5) return `${weeks}w ago`
  const months = Math.floor(days / 30)
  if (months < 12) return `${months}mo ago`
  const years = Math.floor(days / 365)
  return `${years}y ago`
}

const decoratedNotifications = computed(() =>
  notifications.value.map((notification) => ({
    ...notification,
    visual: getTypeVisual(notification.type),
  })),
)

function clampPage(page: number): number {
  return Math.max(1, Math.min(totalPages.value, page))
}

async function refresh() {
  currentPage.value = clampPage(currentPage.value)
  const status = inboxStore.filterStatus
  const offset = (currentPage.value - 1) * itemsPerPage.value

  await inboxStore.refresh({
    status,
    type: null,
    limit: itemsPerPage.value,
    offset,
  })

  if (currentPage.value > totalPages.value) {
    currentPage.value = totalPages.value
    const adjustedOffset = (currentPage.value - 1) * itemsPerPage.value
    await inboxStore.refresh({
      status,
      type: null,
      limit: itemsPerPage.value,
      offset: adjustedOffset,
    })
  }
}

async function handleItemsPerPageChange(size: (typeof PAGE_SIZE_OPTIONS)[number]) {
  if (itemsPerPage.value === size) return
  itemsPerPage.value = size
  currentPage.value = 1
  openMenuId.value = null
  await refresh()
}

async function handleFilterStatus(status: 'all' | 'unread') {
  inboxStore.setFilterStatus(status)
  currentPage.value = 1
  openMenuId.value = null
  await refresh()
}

async function goToPage(page: number) {
  const next = clampPage(page)
  if (next === currentPage.value) return
  currentPage.value = next
  openMenuId.value = null
  await refresh()
}

async function nextPage() {
  await goToPage(currentPage.value + 1)
}

async function prevPage() {
  await goToPage(currentPage.value - 1)
}

async function handleMarkRead(notificationId: string) {
  await inboxStore.markAsRead(notificationId)
  trackEngagementEvent({
    event_name: 'ui.inbox_mark_read',
    source: 'web',
    platform: 'web',
    entity_type: 'inbox_item',
    entity_id: notificationId,
  })
  if (inboxStore.filterStatus === 'unread') {
    await refresh()
  }
}

async function handleMarkAllRead() {
  const updated = await inboxStore.markAllAsRead()
  if (updated > 0) {
    trackEngagementEvent({
      event_name: 'ui.inbox_mark_all_read',
      source: 'web',
      platform: 'web',
      entity_type: 'inbox',
      metadata: { updated_count: updated },
    })
  }
  if (updated > 0) {
    showSuccessToast(
      'Inbox updated',
      `${updated} notification${updated === 1 ? '' : 's'} marked as read`,
    )
  }

  if (inboxStore.filterStatus === 'unread') {
    await refresh()
  }
}

async function handleDelete(notification: InboxNotification) {
  openMenuId.value = null
  const removed = await inboxStore.removeNotification(notification.id)
  if (!removed) {
    showErrorToast('Delete failed', 'Could not remove inbox item')
    return
  }

  if (currentPage.value > totalPages.value) {
    currentPage.value = totalPages.value
  }
  await refresh()
  trackEngagementEvent({
    event_name: 'ui.inbox_delete',
    source: 'web',
    platform: 'web',
    entity_type: 'inbox_item',
    entity_id: notification.id,
    metadata: { notification_type: notification.type },
  })
  showSuccessToast('Notification deleted', 'Inbox item removed')
}

async function handleClearAll() {
  openMenuId.value = null
  const removedCount = await inboxStore.clearAll()
  if (removedCount <= 0) return

  currentPage.value = 1
  await refresh()
  trackEngagementEvent({
    event_name: 'ui.inbox_clear_all',
    source: 'web',
    platform: 'web',
    entity_type: 'inbox',
    metadata: { removed_count: removedCount },
  })
  showSuccessToast(
    'Inbox cleared',
    `${removedCount} notification${removedCount === 1 ? '' : 's'} deleted`,
  )
}

function openAction(notification: {
  action_url: string | null
  id: string
  status: 'unread' | 'read'
}) {
  if (!notification.action_url) return

  if (notification.status === 'unread') {
    void handleMarkRead(notification.id)
  }

  if (notification.action_url.startsWith('/')) {
    void router.push(notification.action_url)
    return
  }

  window.open(notification.action_url, '_blank', 'noopener,noreferrer')
}

function handleViewAction(notification: InboxNotification) {
  openMenuId.value = null
  trackEngagementEvent({
    event_name: 'ui.inbox_open_action',
    source: 'web',
    platform: 'web',
    entity_type: 'inbox_item',
    entity_id: notification.id,
    metadata: { notification_type: notification.type },
  })
  openAction(notification)
}

function toggleMenu(notificationId: string, event: MouseEvent) {
  event.stopPropagation()

  if (openMenuId.value === notificationId) {
    openMenuId.value = null
    return
  }

  const button = event.currentTarget as HTMLElement
  const rect = button.getBoundingClientRect()
  const menuWidth = 208
  menuPositions.value[notificationId] = {
    top: rect.bottom + 8,
    left: Math.max(12, rect.right - menuWidth),
  }

  openMenuId.value = notificationId
}

function handleClickOutside(event: MouseEvent) {
  const target = event.target as HTMLElement
  if (!target.closest('.inbox-menu')) {
    openMenuId.value = null
  }
}

onMounted(() => {
  inboxStore.setFilterType(null)
  document.addEventListener('click', handleClickOutside)
  if (!isBillingGated.value) {
    inboxStore.startPolling()
    void refresh()
  }
})

onBeforeUnmount(() => {
  inboxStore.stopPolling()
  document.removeEventListener('click', handleClickOutside)
})

watch(
  () => isBillingGated.value,
  (billingGateRequired) => {
    if (billingGateRequired) {
      inboxStore.stopPolling()
      return
    }
    inboxStore.startPolling()
    void refresh()
  },
)
</script>

<template>
  <AppLayout>
    <template #breadcrumbs>
      <span class="text-primary font-medium text-sm">Inbox</span>
    </template>

    <template #page-header> </template>

    <div class="space-y-4">
      <FeatureAccessNotice
        v-if="isBillingGated"
        eyebrow="Inbox access"
        title="Unlock live alert notifications."
        description="Browse the inbox layout now. Real run updates, delivery issues, and channel events appear here once your plan is active."
        intent="inbox"
        :highlights="[
          'Alert runs, failures, and connector events collect in one operational feed.',
          'Unread management stays fast once live notifications are flowing.',
          'Reactivating a plan restores the inbox immediately.',
        ]"
      />

      <template v-else>
      <div class="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
        <div class="inline-flex w-fit bg-strata-900/70 rounded-xl p-1 border border-strata-800">
          <button
            @click="handleFilterStatus('all')"
            class="px-3 py-2 rounded-lg text-sm font-medium transition-all"
            :class="
              statusFilter === 'all'
                ? 'bg-strata-800 text-primary'
                : 'text-tertiary hover:text-primary'
            "
          >
            All
          </button>
          <button
            @click="handleFilterStatus('unread')"
            class="px-3 py-2 rounded-lg text-sm font-medium transition-all"
            :class="
              statusFilter === 'unread'
                ? 'bg-strata-800 text-primary'
                : 'text-tertiary hover:text-primary'
            "
          >
            Unread
          </button>
        </div>

        <div class="sm:ml-auto flex items-center gap-2">
          <button
            class="inline-flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl border border-strata-800 bg-strata-900/70 text-sm text-primary hover:bg-strata-800 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            :disabled="unreadCount === 0 || loading"
            @click="handleMarkAllRead"
          >
            <CheckCheck :size="16" />
            <span>Mark all read</span>
          </button>

          <button
            class="inline-flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl border border-rose-500/35 bg-rose-500/10 text-sm text-rose-200 hover:bg-rose-500/20 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            :disabled="totalCount === 0 || loading"
            @click="handleClearAll"
          >
            <Trash2 :size="16" />
            <span>Clear all</span>
          </button>
        </div>
      </div>

      <div
        v-if="loading"
        class="rounded-2xl border border-strata-800 bg-strata-900/40 overflow-hidden"
      >
        <div
          v-for="i in 6"
          :key="i"
          class="px-4 sm:px-5 py-4 border-b border-strata-800 last:border-b-0"
        >
          <div class="flex items-start gap-3">
            <div class="h-9 w-9 rounded-xl shimmer shrink-0" />
            <div class="flex-1 min-w-0">
              <div class="h-4 w-44 shimmer rounded mb-2" />
              <div class="h-3 w-5/6 shimmer rounded mb-2" />
              <div class="h-3 w-2/5 shimmer rounded" />
            </div>
          </div>
        </div>
      </div>

      <div
        v-else-if="decoratedNotifications.length === 0"
        class="rounded-2xl border border-strata-800 bg-strata-900/40 p-12 text-center"
      >
        <div
          class="w-12 h-12 mx-auto mb-3 rounded-xl bg-strata-800/80 border border-strata-700 flex items-center justify-center"
        >
          <Bell :size="20" class="text-tertiary" />
        </div>
        <h2 class="text-lg font-medium text-primary mb-1">No notifications</h2>
        <p class="text-sm text-secondary">
          You&apos;ll see alert run updates, delivery issues, and integration events here.
        </p>
      </div>

      <template v-else>
        <div class="rounded-2xl border border-strata-800 bg-strata-900/40 overflow-hidden">
          <article
            v-for="item in decoratedNotifications"
            :key="item.id"
            class="relative px-4 sm:px-5 py-4 border-b border-strata-800 last:border-b-0 transition-colors group hover:bg-strata-850/35"
            :class="item.status === 'unread' ? 'bg-strata-850/25' : ''"
          >
            <span
              class="absolute left-0 top-4 bottom-4 w-[3px] rounded-full"
              :class="item.status === 'unread' ? item.visual.railClass : 'bg-strata-700'"
            />

            <div class="pl-3 flex items-start gap-3">
              <div
                class="mt-0.5 shrink-0 w-9 h-9 rounded-xl border border-strata-700/70 flex items-center justify-center"
                :class="item.visual.iconClass"
              >
                <component :is="item.visual.icon" :size="16" />
              </div>

              <div class="min-w-0 flex-1">
                <div class="flex flex-wrap items-center gap-2">
                  <h3 class="text-sm font-medium text-primary truncate">{{ item.title }}</h3>
                </div>
                <p
                  class="mt-1.5 text-sm text-secondary leading-relaxed line-clamp-1 transition-all duration-150 group-hover:line-clamp-none"
                >
                  {{ item.message }}
                </p>

                <div class="mt-2.5 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-tertiary">
                  <span :title="formatDateTime(item.created_at)">{{
                    formatRelativeTime(item.created_at)
                  }}</span>
                  <span class="text-subtle">•</span>
                  <span>{{ formatDateTime(item.created_at) }}</span>
                  <button
                    v-if="item.status === 'unread'"
                    class="inline-flex items-center gap-1 text-tertiary hover:text-primary transition-colors"
                    @click="handleMarkRead(item.id)"
                  >
                    <CheckCheck :size="13" />
                    <span>Mark read</span>
                  </button>
                </div>
              </div>

              <div class="relative inbox-menu shrink-0 flex items-start pl-2">
                <button
                  class="inbox-menu p-2 hover:bg-strata-800 rounded-lg transition-all text-tertiary hover:text-primary"
                  :class="{ 'bg-strata-800 text-primary': openMenuId === item.id }"
                  @click.stop="toggleMenu(item.id, $event)"
                >
                  <MoreVertical :size="16" />
                </button>

                <Teleport to="body">
                  <div
                    v-if="openMenuId === item.id"
                    class="inbox-menu fixed w-52 bg-elevated border border-strata-700 rounded-xl shadow-2xl overflow-hidden z-100"
                    :style="{
                      top: `${menuPositions[item.id]?.top}px`,
                      left: `${menuPositions[item.id]?.left}px`,
                    }"
                  >
                    <div class="p-1.5">
                      <button
                        @click.stop="item.action_url ? handleViewAction(item) : undefined"
                        :disabled="!item.action_url"
                        class="w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all hover:bg-strata-700 text-secondary hover:text-primary disabled:opacity-40 disabled:cursor-not-allowed disabled:hover:bg-transparent"
                      >
                        <ExternalLink :size="16" class="shrink-0" />
                        <span class="text-sm font-medium">{{ item.action_label || 'View details' }}</span>
                      </button>

                      <button
                        @click.stop="handleDelete(item)"
                        class="w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all hover:bg-strata-700 text-error hover:text-error"
                      >
                        <Trash2 :size="16" class="shrink-0" />
                        <span class="text-sm font-medium">Delete</span>
                      </button>
                    </div>
                  </div>
                </Teleport>
              </div>
            </div>
          </article>
        </div>

        <div
          class="mt-4 flex flex-col items-start justify-between gap-3 text-sm text-secondary sm:flex-row sm:items-center"
        >
          <div>Showing {{ pageStart }}–{{ pageEnd }} of {{ totalCount }}</div>
          <div class="flex items-center gap-2 sm:gap-3">
            <div class="inline-flex items-center gap-2 rounded-lg border border-strata-800 bg-strata-900/70 p-1">
              <span class="pl-2 pr-1 text-[11px] uppercase tracking-wide text-tertiary">Rows</span>
              <button
                v-for="size in PAGE_SIZE_OPTIONS"
                :key="size"
                @click="handleItemsPerPageChange(size)"
                class="px-2.5 py-1 rounded-md text-xs font-medium transition-all"
                :class="
                  itemsPerPage === size
                    ? 'bg-strata-800 text-primary'
                    : 'text-tertiary hover:text-primary'
                "
              >
                {{ size }}
              </button>
            </div>
            <button
              @click="prevPage"
              :disabled="currentPage === 1"
              class="px-3 py-1.5 rounded-lg border border-strata-800 text-secondary hover:text-primary hover:border-strata-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              Prev
            </button>
            <span class="px-2 text-tertiary"> {{ currentPage }} / {{ totalPages }} </span>
            <button
              @click="nextPage"
              :disabled="currentPage === totalPages"
              class="px-3 py-1.5 rounded-lg border border-strata-800 text-secondary hover:text-primary hover:border-strata-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </template>
      </template>
    </div>
  </AppLayout>
</template>
