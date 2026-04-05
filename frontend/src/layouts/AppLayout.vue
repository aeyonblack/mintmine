<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  PanelLeft,
  X,
  ChevronDown,
  Search,
  Bell,
  Inbox as InboxIcon,
  BarChart3,
  TrendingUp,
  Settings,
  Megaphone,
  MessageCircle,
  LogOut,
  CreditCard,
  ArrowUpRight,
  ArrowDownRight,
  Minus,
} from 'lucide-vue-next'
import LogoSvg from '@/assets/logo_mintmine.svg'
import { getAvatarUrl } from '@/utils/avatars'
import { useInboxStore } from '@/stores/inbox'
import { useAuthStore } from '@/stores/auth'
import { getAlertTracking } from '@/services/alerts'
import type { AlertTrackingItem } from '@/types/alert'
import { buildUpgradePath } from '@/utils/billingAccess'

/**
 * Main Application Layout
 * Enhanced sidebar with navigation items and expandable sections
 * Full-screen responsive layout with integrated sidebar
 */

const route = useRoute()
const router = useRouter()
const inboxStore = useInboxStore()
const authStore = useAuthStore()
const LAST_ALERTS_ROUTE_KEY = 'mintmine-last-alerts-route'
const props = withDefaults(
  defineProps<{
    alignContentRight?: boolean
    contentWidth?: 'default' | 'wide' | 'full'
    contentInset?: boolean
  }>(),
  {
    alignContentRight: false,
    contentWidth: 'default',
    contentInset: true,
  },
)

const contentWidthClass = computed(() => {
  if (props.contentWidth === 'wide') return 'max-w-[1560px]'
  if (props.contentWidth === 'full') return 'max-w-none'
  return 'max-w-[54rem]'
})

// Sidebar state - persisted in localStorage
const SIDEBAR_STATE_KEY = 'mintmine-sidebar-state'
const TRACKING_EXPANDED_KEY = 'mintmine-tracking-expanded'

const showMobileSidebar = ref(false)
const showLeftSidebar = ref(true)

// Expandable sections state
const trackingExpanded = ref(false)

const user = computed(() => {
  const profileName = authStore.displayName || 'there'
  const avatarUrl =
    getAvatarUrl(authStore.appUser?.avatar_id ?? null) || authStore.appUser?.avatar_url || null
  return {
    name: profileName,
    email: authStore.userEmail || '',
    avatarUrl,
    initials: profileName.slice(0, 1).toUpperCase() || 'M',
  }
})

// Main navigation items (with routes)
const mainNavItems = [
  { name: 'Search Box', path: '/home/search', icon: Search },
  { name: 'Smart Alerts', path: '/home/alerts', icon: Bell },
  { name: 'Inbox', path: '/home/inbox', icon: InboxIcon },
  { name: 'Engagement', path: '/home/engagement', icon: BarChart3 },
]

const TRACKING_WINDOW_DAYS = 7
const TRACKING_POLL_INTERVAL_MS = 90_000

const trackedAlerts = ref<AlertTrackingItem[]>([])
const trackedAlertsLoading = ref(false)
const trackedAlertsError = ref<string | null>(null)
let trackingPollTimer: number | null = null

const trackingEmptyText = 'Your tracked alerts show up here once your alerts start running.'
const isBillingGated = computed(() => authStore.billingGateRequired)
const showTrackingSection = computed(() => true)
const trackingUpgradePath = computed(() =>
  buildUpgradePath({
    nextPath: route.fullPath,
    reason: 'billing_required',
    intent: 'alerts',
  }),
)

const trackingPopoverVisible = ref(false)
const trackingPopoverItem = ref<AlertTrackingItem | null>(null)
const trackingPopoverTop = ref(0)
const trackingPopoverLeft = ref(0)
let trackingPopoverHideTimer: number | null = null

const formatTrendPercent = (value: number) => {
  if (!Number.isFinite(value)) return '0%'
  const abs = Math.abs(value)
  const formatted = abs % 1 === 0 ? abs.toFixed(0) : abs.toFixed(1)
  if (value > 0) return `+${formatted}%`
  if (value < 0) return `-${formatted}%`
  return '0%'
}

const getTrendClass = (item: AlertTrackingItem) => {
  if (item.trend_direction === 'up') return 'text-success'
  if (item.trend_direction === 'down') return 'text-error'
  return 'text-muted'
}

const formatDateTime = (value: string | null) => {
  if (!value) return 'Never'
  const parsed = new Date(value)
  if (Number.isNaN(parsed.getTime())) return 'Unknown'
  return parsed.toLocaleString()
}

const getKeywordTrendClass = (direction: AlertTrackingItem['trend_direction']) => {
  if (direction === 'up') return 'text-success'
  if (direction === 'down') return 'text-error'
  return 'text-muted'
}

const trackingPopoverStyle = computed(() => ({
  top: `${trackingPopoverTop.value}px`,
  left: `${trackingPopoverLeft.value}px`,
}))

const clearTrackingPopoverHideTimer = () => {
  if (trackingPopoverHideTimer !== null) {
    window.clearTimeout(trackingPopoverHideTimer)
    trackingPopoverHideTimer = null
  }
}

const closeTrackingPopover = () => {
  clearTrackingPopoverHideTimer()
  trackingPopoverVisible.value = false
  trackingPopoverItem.value = null
}

const positionTrackingPopover = (anchor: DOMRect) => {
  const popoverWidth = 340
  const popoverHeight = 360
  const margin = 12
  const gutter = 10

  let left = anchor.right + gutter
  const maxLeft = window.innerWidth - popoverWidth - margin
  if (left > maxLeft) {
    left = Math.max(margin, anchor.left - popoverWidth - gutter)
  }

  let top = anchor.top
  const maxTop = window.innerHeight - popoverHeight - margin
  if (top > maxTop) {
    top = Math.max(margin, maxTop)
  }

  trackingPopoverTop.value = top
  trackingPopoverLeft.value = left
}

const openTrackingPopover = (event: MouseEvent, item: AlertTrackingItem) => {
  if (!showLeftSidebar.value) return
  clearTrackingPopoverHideTimer()
  trackingPopoverItem.value = item
  trackingPopoverVisible.value = true

  const target = event.currentTarget as HTMLElement | null
  if (target) {
    positionTrackingPopover(target.getBoundingClientRect())
  }
}

const scheduleTrackingPopoverClose = () => {
  clearTrackingPopoverHideTimer()
  trackingPopoverHideTimer = window.setTimeout(() => {
    closeTrackingPopover()
  }, 110)
}

const keepTrackingPopoverOpen = () => {
  clearTrackingPopoverHideTimer()
}

const refreshTrackedAlerts = async (showLoader = true) => {
  if (isBillingGated.value) {
    trackedAlerts.value = []
    trackedAlertsError.value = null
    trackedAlertsLoading.value = false
    return
  }
  if (showLoader) trackedAlertsLoading.value = true
  try {
    const response = await getAlertTracking(TRACKING_WINDOW_DAYS, false, 20)
    trackedAlerts.value = response.items
    trackedAlertsError.value = null
  } catch (error) {
    trackedAlertsError.value = error instanceof Error ? error.message : 'Failed to load tracking'
  } finally {
    if (showLoader) trackedAlertsLoading.value = false
  }
}

// Check if nav item is active
const isNavActive = (path: string) => {
  return route.path === path || route.path.startsWith(path + '/')
}

const getNavBadgeCount = (path: string) => {
  if (path === '/home/inbox') return inboxStore.unreadCount
  return 0
}

const lastAlertsRoute = ref('/home/alerts')

const getNavTarget = (path: string) => {
  return path === '/home/alerts' ? lastAlertsRoute.value || '/home/alerts' : path
}

// Mobile nav items
const mobileNavItems = computed(() => mainNavItems)

const closeMobileSidebar = () => {
  showMobileSidebar.value = false
}

const toggleLeftSidebar = () => {
  showLeftSidebar.value = !showLeftSidebar.value
  if (!showLeftSidebar.value) {
    closeTrackingPopover()
  }
  // Persist state to localStorage
  localStorage.setItem(SIDEBAR_STATE_KEY, JSON.stringify(showLeftSidebar.value))
}

const startShellPolling = () => {
  if (isBillingGated.value) return

  inboxStore.startPolling()
  void inboxStore.fetchUnreadCount()
  void refreshTrackedAlerts(true)

  if (trackingPollTimer === null) {
    trackingPollTimer = window.setInterval(() => {
      void refreshTrackedAlerts(false)
    }, TRACKING_POLL_INTERVAL_MS)
  }
}

const stopShellPolling = () => {
  inboxStore.stopPolling()
  if (trackingPollTimer !== null) {
    window.clearInterval(trackingPollTimer)
    trackingPollTimer = null
  }
  trackedAlerts.value = []
  trackedAlertsError.value = null
  trackedAlertsLoading.value = false
}

// Load persisted state on mount
onMounted(() => {
  const savedAlertsRoute = localStorage.getItem(LAST_ALERTS_ROUTE_KEY)
  if (savedAlertsRoute) {
    lastAlertsRoute.value = savedAlertsRoute
  }

  // Load sidebar state
  const savedSidebarState = localStorage.getItem(SIDEBAR_STATE_KEY)
  if (savedSidebarState !== null) {
    showLeftSidebar.value = JSON.parse(savedSidebarState)
  }

  // Load expandable sections state
  const savedTrackingState = localStorage.getItem(TRACKING_EXPANDED_KEY)
  if (savedTrackingState !== null) {
    trackingExpanded.value = JSON.parse(savedTrackingState)
  }

  // Add click outside handler for user menu
  document.addEventListener('click', handleClickOutside)
  startShellPolling()
})

watch(
  () => route.fullPath,
  (fullPath) => {
    if (route.path.startsWith('/home/alerts')) {
      lastAlertsRoute.value = fullPath
      localStorage.setItem(LAST_ALERTS_ROUTE_KEY, fullPath)
    }
  },
  { immediate: true },
)

// Clean up event listener
onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  stopShellPolling()
  closeTrackingPopover()
})

// Watch and persist expandable section states
const toggleTracking = () => {
  trackingExpanded.value = !trackingExpanded.value
  localStorage.setItem(TRACKING_EXPANDED_KEY, JSON.stringify(trackingExpanded.value))
  if (!trackingExpanded.value) {
    closeTrackingPopover()
  }
  if (trackingExpanded.value && trackedAlerts.value.length === 0 && !isBillingGated.value) {
    void refreshTrackedAlerts(true)
  }
}

// User menu state
const userMenuOpen = ref(false)

// Close user menu when clicking outside
const handleClickOutside = (event: MouseEvent) => {
  if (userMenuOpen.value) {
    const target = event.target as HTMLElement
    const menuElement = document.querySelector('.user-menu-popup')
    const buttonElement = document.querySelector('.user-menu-button')

    if (
      menuElement &&
      buttonElement &&
      !menuElement.contains(target) &&
      !buttonElement.contains(target)
    ) {
      userMenuOpen.value = false
    }
  }
}

function openSettings() {
  userMenuOpen.value = false
  void router.push('/settings/general')
}

function openBilling() {
  userMenuOpen.value = false
  void router.push('/settings/billing')
}

async function handleSignOut() {
  userMenuOpen.value = false
  await authStore.signOut()
  await router.push('/login')
}

watch(
  () => isBillingGated.value,
  (billingGateRequired) => {
    if (billingGateRequired) {
      stopShellPolling()
      closeTrackingPopover()
      return
    }
    startShellPolling()
  },
)
</script>

<template>
  <!-- Main container - Full screen responsive layout -->
  <div class="flex flex-col lg:flex-row h-screen bg-base overflow-hidden">
    <!-- MOBILE - Sidebar overlay -->
    <div
      v-show="showMobileSidebar"
      class="fixed inset-0 bg-surface z-50 lg:hidden overflow-y-auto scrollbar-hide"
    >
      <!-- Mobile sidebar header -->
      <div class="flex justify-between items-center p-4 border-b border-secondary">
        <div class="flex items-center gap-3">
          <img :src="LogoSvg" class="h-8" alt="Logo" />
          <span
            class="text-primary"
            style="
              font-size: 1.75rem;
              font-weight: 900;
              font-family: var(--font-sans);
              letter-spacing: -0.02em;
              line-height: 1;
            "
          >
            MintMine
          </span>
        </div>
        <button
          @click="closeMobileSidebar"
          class="p-2 hover:bg-surface-hover rounded-lg transition-colors"
        >
          <X :size="20" class="text-secondary" />
        </button>
      </div>

      <!-- Mobile sidebar content (same structure as desktop) -->
      <nav class="p-3 space-y-6">
        <!-- Main navigation -->
        <div class="space-y-1">
          <router-link
            v-for="item in mainNavItems"
            :key="item.path"
            :to="getNavTarget(item.path)"
            @click="closeMobileSidebar"
            class="relative flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all"
            :class="
              isNavActive(item.path)
                ? 'bg-container text-primary shadow-border-xs'
                : 'text-secondary hover:bg-surface-hover hover:text-primary'
            "
          >
            <component :is="item.icon" :size="20" />
            <span class="text-sm font-medium">{{ item.name }}</span>
            <span
              v-if="getNavBadgeCount(item.path) > 0"
              class="ml-auto inline-flex h-5 min-w-[20px] items-center justify-center rounded-full bg-[var(--surface-cta)] px-1.5 text-[11px] font-semibold text-[var(--action-primary-text)]"
            >
              {{ getNavBadgeCount(item.path) > 99 ? '99+' : getNavBadgeCount(item.path) }}
            </span>
          </router-link>
        </div>

        <!-- Separator -->
        <div class="border-t border-secondary"></div>

        <!-- Tracking section -->
        <div class="font-mono">
          <button
            @click="toggleTracking"
            class="w-full flex items-center justify-between px-3 py-2 text-muted hover:text-primary transition-colors"
          >
            <div class="flex items-center gap-2">
              <TrendingUp :size="16" />
              <span class="text-[11px] font-semibold uppercase tracking-wide">Tracking</span>
            </div>
            <ChevronDown
              :size="16"
              class="transition-transform"
              :class="{ 'rotate-180': !trackingExpanded }"
            />
          </button>
          <div v-show="trackingExpanded" class="mt-1 space-y-1">
            <div v-if="isBillingGated" class="px-3 py-2">
              <p class="text-xs leading-relaxed text-muted">
                Tracking wakes up once alerts are active and billing is live.
              </p>
              <router-link
                :to="trackingUpgradePath"
                class="mt-2 inline-flex items-center rounded-full bg-[var(--action-primary-bg)] px-3 py-1.5 text-[11px] font-semibold uppercase tracking-[0.18em] text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)]"
              >
                Unlock tracking
              </router-link>
            </div>
            <div v-else-if="trackedAlertsLoading" class="px-3 py-2 text-xs text-muted">
              Loading tracking data...
            </div>
            <div v-else-if="trackedAlertsError" class="px-3 py-2 text-xs text-error">
              Unable to load tracking right now.
            </div>
            <div v-else-if="trackedAlerts.length === 0" class="px-3 py-2 text-xs text-muted">
              {{ trackingEmptyText }}
            </div>
            <template v-else>
              <router-link
                v-for="item in trackedAlerts"
                :key="item.alert_id"
                :to="`/home/alerts/${item.alert_id}`"
                class="flex items-center justify-between gap-3 px-3 py-2 rounded-lg text-secondary hover:bg-surface-hover hover:text-primary transition-all"
              >
                <div class="min-w-0 flex-1">
                  <p class="text-[12px] font-medium truncate">{{ item.alert_name }}</p>
                </div>
                <div
                  class="flex items-center gap-1 shrink-0 text-[11px] font-semibold"
                  :class="getTrendClass(item)"
                >
                  <ArrowUpRight v-if="item.trend_direction === 'up'" :size="12" />
                  <ArrowDownRight v-else-if="item.trend_direction === 'down'" :size="12" />
                  <Minus v-else :size="12" />
                  <span class="tabular-nums">
                    {{ formatTrendPercent(item.mention_change_pct) }}
                  </span>
                </div>
              </router-link>
            </template>
          </div>
        </div>
      </nav>

      <!-- Mobile user menu -->
      <div class="absolute bottom-0 left-0 right-0 p-4 border-t border-secondary bg-surface">
        <div class="flex items-center gap-3">
          <div
            class="flex h-10 w-10 items-center justify-center overflow-hidden rounded-full border border-secondary bg-surface-inset"
          >
            <img
              v-if="user.avatarUrl"
              :src="user.avatarUrl"
              alt="User avatar"
              class="w-full h-full object-cover"
            />
            <span v-else class="text-sm font-bold text-[var(--text-primary)]">{{
              user.initials
            }}</span>
          </div>
          <div class="flex-1">
            <p class="text-sm font-medium text-primary">{{ user.name }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- MOBILE - Top nav (REMOVED) -->

    <!-- DESKTOP - Integrated Sidebar (Floating with rounded corners) -->
    <div class="hidden lg:flex p-3 relative">
      <!-- User Menu Popup - Independent of sidebar -->
      <div
        v-if="userMenuOpen"
        class="user-menu-popup fixed overflow-hidden rounded-xl border border-secondary bg-elevated shadow-2xl"
        :style="{
          bottom: '5rem',
          left: '1.75rem',
          width: showLeftSidebar ? '16.5rem' : '16rem',
          zIndex: 100,
        }"
      >
        <!-- User Info -->
        <div class="flex items-center gap-3 border-b border-secondary px-4 py-4">
          <div
            class="flex h-12 w-12 shrink-0 items-center justify-center overflow-hidden rounded-full border border-secondary bg-surface-inset"
          >
            <img
              v-if="user.avatarUrl"
              :src="user.avatarUrl"
              alt="User avatar"
              class="w-full h-full object-cover"
            />
            <span v-else class="text-base font-bold text-[var(--text-primary)]">{{
              user.initials
            }}</span>
          </div>
          <div class="flex-1 min-w-0">
            <p class="truncate text-sm font-semibold text-primary">{{ user.name }}</p>
            <p class="truncate text-xs text-tertiary">{{ user.email }}</p>
          </div>
        </div>

        <!-- Menu Items -->
        <div class="py-2">
          <button
            @click="openSettings"
            class="flex w-full cursor-pointer items-center gap-3 px-4 py-2.5 text-left text-secondary transition-all hover:bg-surface-hover hover:text-primary"
          >
            <Settings :size="18" class="shrink-0" />
            <span class="text-sm">Settings</span>
          </button>

          <button
            @click="openBilling"
            class="flex w-full cursor-pointer items-center gap-3 px-4 py-2.5 text-left text-secondary transition-all hover:bg-surface-hover hover:text-primary"
          >
            <CreditCard :size="18" class="shrink-0" />
            <span class="text-sm">Upgrade plan</span>
          </button>

          <button
            @click="() => {}"
            class="flex w-full cursor-pointer items-center gap-3 px-4 py-2.5 text-left text-secondary transition-all hover:bg-surface-hover hover:text-primary"
          >
            <Megaphone :size="18" class="shrink-0" />
            <span class="text-sm">Feedback</span>
          </button>

          <button
            @click="() => {}"
            class="flex w-full cursor-pointer items-center gap-3 px-4 py-2.5 text-left text-secondary transition-all hover:bg-surface-hover hover:text-primary"
          >
            <MessageCircle :size="18" class="shrink-0" />
            <span class="text-sm">Contact</span>
          </button>
        </div>

        <!-- Log Out -->
        <div class="border-t border-secondary">
          <button
            @click="handleSignOut"
            class="flex w-full cursor-pointer items-center gap-3 px-4 py-3 text-left text-error transition-all hover:bg-error/10 hover:text-error"
          >
            <LogOut :size="18" class="shrink-0" />
            <span class="text-sm font-medium">Log out</span>
          </button>
        </div>
      </div>

      <aside
        class="flex flex-col bg-surface border border-secondary rounded-2xl transition-all duration-300 overflow-hidden"
        :class="showLeftSidebar ? 'w-72' : 'w-20'"
        style="
          height: calc(100vh - 1.5rem);
          box-shadow:
            0 18px 34px -24px rgba(0, 0, 0, 0.75),
            0 0 0 1px rgba(255, 255, 255, 0.03);
        "
      >
        <!-- Logo -->
        <div
          class="py-6 border-b border-secondary shrink-0 transition-all duration-300"
          :class="showLeftSidebar ? 'px-6' : 'px-0 flex justify-center'"
        >
          <router-link
            :to="getNavTarget('/home/search')"
            class="flex items-center transition-all duration-300"
            :class="showLeftSidebar ? 'gap' : 'justify-center'"
          >
            <img :src="LogoSvg" class="h-7" alt="Logo" />
            <span
              class="text-primary whitespace-nowrap overflow-hidden transition-all duration-300 ease-in-out"
              :class="showLeftSidebar ? 'w-auto opacity-100 ml-3' : 'w-0 opacity-0 ml-0'"
              style="
                font-size: 1.75rem;
                font-weight: 900;
                font-family: var(--font-sans);
                letter-spacing: -0.02em;
                line-height: 1;
              "
            >
              MintMine
            </span>
          </router-link>
        </div>

        <!-- Navigation content -->
        <nav class="flex-1 overflow-y-auto p-3 space-y-6 scrollbar-hide">
          <!-- Main navigation -->
          <div class="space-y-1">
            <router-link
              v-for="item in mainNavItems"
              :key="item.path"
              :to="getNavTarget(item.path)"
              class="relative flex items-center px-3 py-2.5 rounded-lg transition-all"
              :class="[
                isNavActive(item.path)
                  ? 'bg-container text-primary shadow-border-xs'
                  : 'text-secondary hover:bg-surface-hover hover:text-primary',
                !showLeftSidebar ? 'justify-center' : '',
              ]"
            >
              <component :is="item.icon" :size="20" class="shrink-0" />
              <span
                class="text-sm font-medium whitespace-nowrap overflow-hidden transition-all duration-300 ease-in-out"
                :class="showLeftSidebar ? 'w-auto opacity-100 ml-3' : 'w-0 opacity-0 ml-0'"
              >
                {{ item.name }}
              </span>
              <span
                v-if="getNavBadgeCount(item.path) > 0"
                class="inline-flex items-center justify-center rounded-full bg-[var(--surface-cta)] text-[11px] font-semibold text-[var(--action-primary-text)]"
                :class="
                  showLeftSidebar
                    ? 'ml-auto h-5 min-w-[20px] px-1.5'
                    : 'absolute top-1.5 right-1.5 h-2.5 w-2.5 min-w-0 px-0'
                "
              >
                {{
                  showLeftSidebar
                    ? getNavBadgeCount(item.path) > 99
                      ? '99+'
                      : getNavBadgeCount(item.path)
                    : ''
                }}
              </span>
            </router-link>
          </div>

          <!-- Secondary Sections (Visually hidden when collapsed, but state persists) -->
          <div
            class="transition-all duration-300 overflow-hidden"
            :class="showLeftSidebar ? 'opacity-100' : 'opacity-0 h-0'"
          >
            <!-- Separator -->
            <div class="border-t border-secondary mb-6"></div>

            <!-- Tracking section -->
            <div v-if="showTrackingSection" class="font-mono">
              <button
                @click="toggleTracking"
                class="w-full flex items-center justify-between px-3 py-2 text-muted hover:text-primary transition-colors"
              >
                <div class="flex items-center gap-2">
                  <TrendingUp :size="16" />
                  <span class="text-[11px] font-semibold uppercase tracking-wide">Tracking</span>
                </div>
                <ChevronDown
                  :size="16"
                  class="transition-transform"
                  :class="{ 'rotate-180': !trackingExpanded }"
                />
              </button>
              <div v-show="trackingExpanded" class="mt-1 space-y-1">
                <div v-if="isBillingGated" class="px-3 py-2">
                  <p class="text-xs leading-relaxed text-muted">
                    Tracking becomes live once alerts are active again.
                  </p>
                  <router-link
                    :to="trackingUpgradePath"
                    class="mt-2 inline-flex items-center rounded-full bg-[var(--action-primary-bg)] px-3 py-1.5 text-[11px] font-semibold uppercase tracking-[0.18em] text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)]"
                  >
                    Unlock tracking
                  </router-link>
                </div>
                <div v-else-if="trackedAlertsLoading" class="px-3 py-2 text-xs text-muted">
                  Loading tracking data...
                </div>
                <div v-else-if="trackedAlertsError" class="px-3 py-2 text-xs text-error">
                  Unable to load tracking right now.
                </div>
                <div v-else-if="trackedAlerts.length === 0" class="px-3 py-2 text-xs text-muted">
                  {{ trackingEmptyText }}
                </div>
                <template v-else>
                  <router-link
                    v-for="item in trackedAlerts"
                    :key="item.alert_id"
                    :to="`/home/alerts/${item.alert_id}`"
                    class="flex items-center justify-between gap-3 px-3 py-2 text-secondary hover:bg-surface-hover hover:text-primary rounded-lg transition-all"
                    @mouseenter="openTrackingPopover($event, item)"
                    @mouseleave="scheduleTrackingPopoverClose"
                  >
                    <div class="min-w-0 flex-1">
                      <p class="text-[12px] font-medium truncate">{{ item.alert_name }}</p>
                    </div>
                    <div
                      class="flex items-center gap-1 shrink-0 text-[11px] font-semibold"
                      :class="getTrendClass(item)"
                    >
                      <ArrowUpRight v-if="item.trend_direction === 'up'" :size="12" />
                      <ArrowDownRight v-else-if="item.trend_direction === 'down'" :size="12" />
                      <Minus v-else :size="12" />
                      <span class="tabular-nums">
                        {{ formatTrendPercent(item.mention_change_pct) }}
                      </span>
                    </div>
                  </router-link>
                </template>
              </div>
            </div>
          </div>
        </nav>

        <!-- User menu at bottom -->
        <div class="shrink-0 p-4 border-t border-secondary">
          <!-- User Button -->
          <button
            @click="userMenuOpen = !userMenuOpen"
            class="user-menu-button w-full flex items-center px-3 py-2 rounded-lg hover:bg-surface-hover transition-all"
            :class="{ 'justify-center': !showLeftSidebar, 'gap-3': showLeftSidebar }"
          >
            <div
              class="flex h-9 w-9 shrink-0 items-center justify-center overflow-hidden rounded-full border border-secondary bg-surface-inset"
            >
              <img
                v-if="user.avatarUrl"
                :src="user.avatarUrl"
                alt="User avatar"
                class="w-full h-full object-cover"
              />
              <span v-else class="text-sm font-bold text-[var(--text-primary)]">{{
                user.initials
              }}</span>
            </div>
            <div
              class="flex-1 text-left whitespace-nowrap overflow-hidden transition-all duration-300 ease-in-out"
              :class="showLeftSidebar ? 'w-auto opacity-100 ml-0' : 'w-0 opacity-0'"
            >
              <p class="text-sm font-light truncate">{{ user.name }}</p>
            </div>
          </button>
        </div>
      </aside>
    </div>

    <!-- Tracking Popover (Desktop floating panel) -->
    <div
      v-if="trackingPopoverVisible && trackingPopoverItem && showLeftSidebar"
      class="hidden lg:block fixed z-[120] w-[340px] max-h-[70vh] overflow-y-auto rounded-xl border border-secondary bg-elevated p-3.5"
      :style="trackingPopoverStyle"
      @mouseenter="keepTrackingPopoverOpen"
      @mouseleave="scheduleTrackingPopoverClose"
    >
      <div v-if="showTrackingSection" class="font-mono">
        <div class="flex items-start justify-between gap-3 border-b border-secondary pb-2.5">
          <div class="min-w-0">
            <p class="text-[12px] uppercase tracking-wide text-muted">Alert Tracking</p>
            <p class="mt-1 text-[13px] font-semibold text-primary truncate">
              {{ trackingPopoverItem.alert_name }}
            </p>
          </div>
          <div
            class="mt-0.5 flex items-center gap-1 text-[11px] font-semibold tabular-nums"
            :class="getTrendClass(trackingPopoverItem)"
          >
            <ArrowUpRight v-if="trackingPopoverItem.trend_direction === 'up'" :size="12" />
            <ArrowDownRight v-else-if="trackingPopoverItem.trend_direction === 'down'" :size="12" />
            <Minus v-else :size="12" />
            <span>{{ formatTrendPercent(trackingPopoverItem.mention_change_pct) }}</span>
          </div>
        </div>

        <div class="mt-3 space-y-1.5 text-[11px] text-secondary">
          <p class="flex items-center justify-between">
            <span>Mentions (7d)</span>
            <span class="tabular-nums text-primary">{{
              trackingPopoverItem.mention_count_current
            }}</span>
          </p>
          <p class="flex items-center justify-between">
            <span>Previous window</span>
            <span class="tabular-nums text-primary">{{
              trackingPopoverItem.mention_count_previous
            }}</span>
          </p>
          <p class="flex items-center justify-between">
            <span>Runs</span>
            <span class="tabular-nums text-primary">{{ trackingPopoverItem.runs_current }}</span>
          </p>
          <p class="flex items-center justify-between">
            <span>Success rate</span>
            <span class="tabular-nums text-primary"
              >{{ trackingPopoverItem.run_success_rate.toFixed(0) }}%</span
            >
          </p>
        </div>

        <div class="mt-3 border-t border-secondary pt-2.5">
          <p class="text-[11px] uppercase tracking-wide text-muted">Keywords</p>
          <p
            v-if="trackingPopoverItem.keywords_tracked.length === 0"
            class="mt-2 text-[11px] text-muted"
          >
            No parsed keywords found for this alert.
          </p>
          <div v-else class="mt-2 space-y-1.5">
            <p class="text-[11px] text-secondary truncate">
              {{ trackingPopoverItem.keywords_tracked.join('; ') }}
            </p>

            <div class="mt-2 space-y-1">
              <div
                v-for="keywordStat in trackingPopoverItem.keyword_stats"
                :key="`${trackingPopoverItem.alert_id}-${keywordStat.keyword}`"
                class="flex items-center justify-between gap-2 rounded-md px-1 py-1 hover:bg-surface-hover"
              >
                <span class="text-[11px] text-primary truncate">{{ keywordStat.keyword }}</span>
                <div class="flex items-center gap-2 shrink-0">
                  <span class="text-[11px] tabular-nums text-muted">{{
                    keywordStat.hits_current
                  }}</span>
                  <span
                    class="text-[11px] font-semibold tabular-nums"
                    :class="getKeywordTrendClass(keywordStat.trend_direction)"
                  >
                    {{ formatTrendPercent(keywordStat.hit_change_pct) }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="mt-3 border-t border-secondary pt-2.5 text-[11px] text-muted space-y-1">
          <p class="flex items-center justify-between gap-2">
            <span>Last run</span>
            <span class="truncate text-secondary">{{
              formatDateTime(trackingPopoverItem.last_run_at)
            }}</span>
          </p>
          <p class="flex items-center justify-between gap-2">
            <span>Next run</span>
            <span class="truncate text-secondary">{{
              formatDateTime(trackingPopoverItem.next_run_at)
            }}</span>
          </p>
        </div>
      </div>
    </div>

    <!-- SHARED - Main content -->
    <main class="flex-1 overflow-y-auto bg-base scrollbar-hide">
      <div
        class="w-full min-h-full px-4 lg:px-8 pb-6"
        :class="[
          contentWidthClass,
          props.alignContentRight ? 'mx-0 lg:ml-auto lg:mr-0' : 'mx-auto',
        ]"
      >
        <!-- Top bar: Sidebar toggle + Breadcrumbs (sticky) -->
        <div class="hidden lg:flex items-center gap-3 sticky top-0 z-10 bg-base pt-4 pb-3">
          <button
            @click="toggleLeftSidebar"
            class="p-2 text-secondary hover:text-primary hover:bg-surface-hover rounded-lg transition-all"
          >
            <PanelLeft :size="20" />
          </button>

          <!-- Breadcrumbs slot -->
          <slot name="breadcrumbs"></slot>
        </div>

        <!-- Content (indented to align with breadcrumb text) -->
        <div :class="props.contentInset ? 'lg:pl-12' : ''">
          <slot name="page-header"></slot>
          <slot></slot>
        </div>
      </div>
    </main>

    <!-- MOBILE - Bottom Nav -->
    <nav
      class="lg:hidden bg-surface shrink-0 z-10 pb-[env(safe-area-inset-bottom)] border-t border-secondary"
    >
      <div class="flex justify-around py-2 px-3">
        <router-link
          v-for="item in mobileNavItems"
          :key="item.path"
          :to="getNavTarget(item.path)"
          class="flex flex-col items-center gap-1 px-3 py-2 min-w-0"
        >
          <div class="relative">
            <component
              :is="item.icon"
              :size="20"
              :class="isNavActive(item.path) ? 'text-primary' : 'text-muted'"
            />
            <span
              v-if="getNavBadgeCount(item.path) > 0"
              class="absolute -top-1.5 -right-2 inline-flex h-4 min-w-[16px] items-center justify-center rounded-full bg-[var(--surface-cta)] px-1 text-[9px] font-semibold text-[var(--action-primary-text)]"
            >
              {{ getNavBadgeCount(item.path) > 99 ? '99+' : getNavBadgeCount(item.path) }}
            </span>
          </div>
          <span
            class="text-[10px] font-medium truncate"
            :class="isNavActive(item.path) ? 'text-primary' : 'text-muted'"
          >
            {{ item.name }}
          </span>
        </router-link>
      </div>
    </nav>
  </div>
</template>
