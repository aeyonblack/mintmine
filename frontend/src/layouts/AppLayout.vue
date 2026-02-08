<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import {
  Menu,
  PanelLeft,
  X,
  ChevronDown,
  Plus,
  Search,
  Bell,
  Inbox as InboxIcon,
  Library,
  BarChart3,
  FolderOpen,
  Users,
  TrendingUp,
  Settings,
  Megaphone,
  MessageCircle,
  LogOut,
  CreditCard,
} from 'lucide-vue-next'
import LogoSvg from '@/assets/logo_mintmine.svg'
import GeorgeAvatar from '@/assets/avatars/kathy.svg'
import { useInboxStore } from '@/stores/inbox'

/**
 * Main Application Layout
 * Enhanced sidebar with navigation items and expandable sections
 * Full-screen responsive layout with integrated sidebar
 */

const route = useRoute()
const inboxStore = useInboxStore()
const LAST_ALERTS_ROUTE_KEY = 'mintmine-last-alerts-route'

// Sidebar state - persisted in localStorage
const SIDEBAR_STATE_KEY = 'mintmine-sidebar-state'
const PROJECTS_EXPANDED_KEY = 'mintmine-projects-expanded'
const COMPETITORS_EXPANDED_KEY = 'mintmine-competitors-expanded'
const TRACKING_EXPANDED_KEY = 'mintmine-tracking-expanded'

const showMobileSidebar = ref(false)
const showLeftSidebar = ref(true)

// Expandable sections state
const projectsExpanded = ref(true)
const competitorsExpanded = ref(false)
const trackingExpanded = ref(false)

// Mock user data
const user = {
  name: 'Tanyaradzwa Masvita',
  email: 'tanyamasvitaog@gmail.com',
  avatar: null,
}

// Main navigation items (with routes)
const mainNavItems = [
  { name: 'Search Box', path: '/app/search', icon: Search },
  { name: 'Smart Alerts', path: '/app/alerts', icon: Bell },
  { name: 'Inbox', path: '/app/inbox', icon: InboxIcon },
  { name: 'Library', path: '/app/library', icon: Library },
  { name: 'Engagement', path: '/app/engagement', icon: BarChart3 },
]

// Mock data for expandable sections
const projects = ref([
  { id: 1, name: 'SaaS Startup', active: true },
  { id: 2, name: 'E-commerce Platform', active: false },
  { id: 3, name: 'Mobile App', active: false },
])

const competitors = ref([
  { id: 1, name: 'Competitor A', mentions: 24 },
  { id: 2, name: 'Competitor B', mentions: 18 },
])

const trackedKeywords = ref([
  { id: 1, keyword: 'reddit marketing', trend: '+12%' },
  { id: 2, keyword: 'saas growth', trend: '-3%' },
  { id: 3, keyword: 'startup tips', trend: '+5%' },
])

// Check if nav item is active
const isNavActive = (path: string) => {
  return route.path === path || route.path.startsWith(path + '/')
}

const getNavBadgeCount = (path: string) => {
  if (path === '/app/inbox') return inboxStore.unreadCount
  return 0
}

const lastAlertsRoute = ref('/app/alerts')

const getNavTarget = (path: string) => {
  if (path === '/app/alerts') {
    return lastAlertsRoute.value || '/app/alerts'
  }
  return path
}

// Mobile nav items
const mobileNavItems = computed(() => mainNavItems)

const toggleMobileSidebar = () => {
  showMobileSidebar.value = !showMobileSidebar.value
}

const closeMobileSidebar = () => {
  showMobileSidebar.value = false
}

const toggleLeftSidebar = () => {
  showLeftSidebar.value = !showLeftSidebar.value
  // Persist state to localStorage
  localStorage.setItem(SIDEBAR_STATE_KEY, JSON.stringify(showLeftSidebar.value))
}

const getUserInitials = (name: string) => {
  return name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)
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
  const savedProjectsState = localStorage.getItem(PROJECTS_EXPANDED_KEY)
  if (savedProjectsState !== null) {
    projectsExpanded.value = JSON.parse(savedProjectsState)
  }

  const savedCompetitorsState = localStorage.getItem(COMPETITORS_EXPANDED_KEY)
  if (savedCompetitorsState !== null) {
    competitorsExpanded.value = JSON.parse(savedCompetitorsState)
  }

  const savedTrackingState = localStorage.getItem(TRACKING_EXPANDED_KEY)
  if (savedTrackingState !== null) {
    trackingExpanded.value = JSON.parse(savedTrackingState)
  }

  // Add click outside handler for user menu
  document.addEventListener('click', handleClickOutside)
  inboxStore.startPolling()
  void inboxStore.fetchUnreadCount()
})

watch(
  () => route.fullPath,
  (fullPath) => {
    if (route.path.startsWith('/app/alerts')) {
      lastAlertsRoute.value = fullPath
      localStorage.setItem(LAST_ALERTS_ROUTE_KEY, fullPath)
    }
  },
  { immediate: true },
)

// Clean up event listener
onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  inboxStore.stopPolling()
})

// Watch and persist expandable section states
const toggleProjects = () => {
  projectsExpanded.value = !projectsExpanded.value
  localStorage.setItem(PROJECTS_EXPANDED_KEY, JSON.stringify(projectsExpanded.value))
}

const toggleCompetitors = () => {
  competitorsExpanded.value = !competitorsExpanded.value
  localStorage.setItem(COMPETITORS_EXPANDED_KEY, JSON.stringify(competitorsExpanded.value))
}

const toggleTracking = () => {
  trackingExpanded.value = !trackingExpanded.value
  localStorage.setItem(TRACKING_EXPANDED_KEY, JSON.stringify(trackingExpanded.value))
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
              class="ml-auto inline-flex h-5 min-w-[20px] items-center justify-center rounded-full bg-white/20 px-1.5 text-[11px] font-semibold text-white"
            >
              {{ getNavBadgeCount(item.path) > 99 ? '99+' : getNavBadgeCount(item.path) }}
            </span>
          </router-link>
        </div>

        <!-- Separator -->
        <div class="border-t border-secondary"></div>

        <!-- Projects section -->
        <div>
          <button
            @click="toggleProjects"
            class="w-full flex items-center justify-between px-3 py-2 text-muted hover:text-primary transition-colors"
          >
            <div class="flex items-center gap-2">
              <FolderOpen :size="16" />
              <span class="text-xs font-semibold uppercase tracking-wider">Projects</span>
            </div>
            <ChevronDown
              :size="16"
              class="transition-transform"
              :class="{ 'rotate-180': !projectsExpanded }"
            />
          </button>
          <div v-show="projectsExpanded" class="mt-1 space-y-0.5">
            <button
              v-for="project in projects"
              :key="project.id"
              class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-left transition-all"
              :class="
                project.active
                  ? 'bg-container text-primary shadow-border-xs'
                  : 'text-secondary hover:bg-surface-hover hover:text-primary'
              "
            >
              <div
                class="w-2 h-2 rounded-full"
                :class="project.active ? 'bg-brand' : 'bg-muted'"
              ></div>
              <span class="text-sm truncate">{{ project.name }}</span>
            </button>
            <button
              class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-secondary hover:bg-surface-hover hover:text-primary transition-all"
            >
              <Plus :size="16" />
              <span class="text-sm">New Project</span>
            </button>
          </div>
        </div>

        <!-- Competitors section -->
        <div>
          <button
            @click="toggleCompetitors"
            class="w-full flex items-center justify-between px-3 py-2 text-muted hover:text-primary transition-colors"
          >
            <div class="flex items-center gap-2">
              <Users :size="16" />
              <span class="text-xs font-semibold uppercase tracking-wider">Competitors</span>
            </div>
            <ChevronDown
              :size="16"
              class="transition-transform"
              :class="{ 'rotate-180': !competitorsExpanded }"
            />
          </button>
          <div v-show="competitorsExpanded" class="mt-1 space-y-0.5">
            <div
              v-for="competitor in competitors"
              :key="competitor.id"
              class="flex items-center justify-between px-3 py-2 text-secondary hover:bg-surface-hover hover:text-primary rounded-lg transition-all"
            >
              <span class="text-sm truncate">{{ competitor.name }}</span>
              <span class="text-xs text-muted">{{ competitor.mentions }}</span>
            </div>
            <button
              class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-secondary hover:bg-surface-hover hover:text-primary transition-all"
            >
              <Plus :size="16" />
              <span class="text-sm">Add Competitor</span>
            </button>
          </div>
        </div>

        <!-- Tracking section -->
        <div>
          <button
            @click="toggleTracking"
            class="w-full flex items-center justify-between px-3 py-2 text-muted hover:text-primary transition-colors"
          >
            <div class="flex items-center gap-2">
              <TrendingUp :size="16" />
              <span class="text-xs font-semibold uppercase tracking-wider">Tracking</span>
            </div>
            <ChevronDown
              :size="16"
              class="transition-transform"
              :class="{ 'rotate-180': !trackingExpanded }"
            />
          </button>
          <div v-show="trackingExpanded" class="mt-1 space-y-0.5">
            <div
              v-for="keyword in trackedKeywords"
              :key="keyword.id"
              class="flex items-center justify-between px-3 py-2 text-secondary hover:bg-surface-hover hover:text-primary rounded-lg transition-all"
            >
              <span class="text-sm truncate">{{ keyword.keyword }}</span>
              <span
                class="text-xs"
                :class="keyword.trend.startsWith('+') ? 'text-success' : 'text-error'"
              >
                {{ keyword.trend }}
              </span>
            </div>
          </div>
        </div>
      </nav>

      <!-- Mobile user menu -->
      <div class="absolute bottom-0 left-0 right-0 p-4 border-t border-secondary bg-surface">
        <div class="flex items-center gap-3">
          <div
            class="w-10 h-10 rounded-full bg-strata-700/50 border border-strata-600/50 flex items-center justify-center overflow-hidden"
          >
            <img :src="GeorgeAvatar" alt="User avatar" class="w-full h-full object-cover" />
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
        class="user-menu-popup fixed bg-strata-900 border border-strata-700 rounded-xl overflow-hidden shadow-2xl"
        :style="{
          bottom: '5rem',
          left: '1.75rem',
          width: showLeftSidebar ? '14.5rem' : '16rem',
          zIndex: 100,
        }"
      >
        <!-- User Info -->
        <div class="px-4 py-4 border-b border-strata-700 flex items-center gap-3">
          <div
            class="w-12 h-12 rounded-full bg-strata-700/50 border border-strata-600/50 flex items-center justify-center overflow-hidden shrink-0"
          >
            <img :src="GeorgeAvatar" alt="User avatar" class="w-full h-full object-cover" />
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-white font-semibold text-sm truncate">{{ user.name }}</p>
            <p class="text-slate-400 text-xs truncate">{{ user.email }}</p>
          </div>
        </div>

        <!-- Menu Items -->
        <div class="py-2">
          <button
            @click="() => {}"
            class="w-full flex items-center gap-3 px-4 py-2.5 text-slate-300 hover:bg-strata-800 hover:text-white transition-all text-left cursor-pointer"
          >
            <Settings :size="18" class="shrink-0" />
            <span class="text-sm">Settings</span>
          </button>

          <button
            @click="() => {}"
            class="w-full flex items-center gap-3 px-4 py-2.5 text-slate-300 hover:bg-strata-800 hover:text-white transition-all text-left cursor-pointer"
          >
            <CreditCard :size="18" class="shrink-0" />
            <span class="text-sm">Upgrade plan</span>
          </button>

          <button
            @click="() => {}"
            class="w-full flex items-center gap-3 px-4 py-2.5 text-slate-300 hover:bg-strata-800 hover:text-white transition-all text-left cursor-pointer"
          >
            <Megaphone :size="18" class="shrink-0" />
            <span class="text-sm">Feedback</span>
          </button>

          <button
            @click="() => {}"
            class="w-full flex items-center gap-3 px-4 py-2.5 text-slate-300 hover:bg-strata-800 hover:text-white transition-all text-left cursor-pointer"
          >
            <MessageCircle :size="18" class="shrink-0" />
            <span class="text-sm">Contact</span>
          </button>
        </div>

        <!-- Log Out -->
        <div class="border-t border-strata-700">
          <button
            @click="() => {}"
            class="w-full flex items-center gap-3 px-4 py-3 text-red-400 hover:bg-strata-800 hover:text-red-300 transition-all text-left cursor-pointer"
          >
            <LogOut :size="18" class="shrink-0" />
            <span class="text-sm font-medium">Log out</span>
          </button>
        </div>
      </div>

      <aside
        class="flex flex-col bg-surface border border-secondary rounded-2xl transition-all duration-300 overflow-hidden"
        :class="showLeftSidebar ? 'w-64' : 'w-20'"
        style="
          height: calc(100vh - 1.5rem);
          box-shadow:
            0 10px 20px -10px rgba(0, 0, 0, 0.5),
            0 0 0 0.5px rgba(163, 230, 53, 0.05);
        "
      >
        <!-- Logo -->
        <div
          class="py-6 border-b border-secondary shrink-0 transition-all duration-300"
          :class="showLeftSidebar ? 'px-6' : 'px-0 flex justify-center'"
        >
          <router-link
            to="/app/search"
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
                class="inline-flex items-center justify-center rounded-full bg-white/20 text-[11px] font-semibold text-white"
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

            <!-- Projects section -->
            <div class="mb-6">
              <button
                @click="toggleProjects"
                class="w-full flex items-center justify-between px-3 py-2 text-muted hover:text-primary transition-colors"
              >
                <div class="flex items-center gap-2">
                  <FolderOpen :size="16" />
                  <span class="text-xs font-semibold uppercase tracking-wider">Projects</span>
                </div>
                <ChevronDown
                  :size="16"
                  class="transition-transform"
                  :class="{ 'rotate-180': !projectsExpanded }"
                />
              </button>
              <div v-show="projectsExpanded" class="mt-1 space-y-0.5">
                <button
                  v-for="project in projects"
                  :key="project.id"
                  class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-left transition-all"
                  :class="
                    project.active
                      ? 'bg-container text-primary shadow-border-xs'
                      : 'text-secondary hover:bg-surface-hover hover:text-primary'
                  "
                >
                  <div
                    class="w-2 h-2 rounded-full"
                    :class="project.active ? 'bg-brand' : 'bg-muted'"
                  ></div>
                  <span class="text-sm truncate">{{ project.name }}</span>
                </button>
                <button
                  class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-secondary hover:bg-surface-hover hover:text-primary transition-all text-left"
                >
                  <Plus :size="16" />
                  <span class="text-sm">New Project</span>
                </button>
              </div>
            </div>

            <!-- Competitors section -->
            <div class="mb-6">
              <button
                @click="toggleCompetitors"
                class="w-full flex items-center justify-between px-3 py-2 text-muted hover:text-primary transition-colors"
              >
                <div class="flex items-center gap-2">
                  <Users :size="16" />
                  <span class="text-xs font-semibold uppercase tracking-wider">Competitors</span>
                </div>
                <ChevronDown
                  :size="16"
                  class="transition-transform"
                  :class="{ 'rotate-180': !competitorsExpanded }"
                />
              </button>
              <div v-show="competitorsExpanded" class="mt-1 space-y-0.5">
                <div
                  v-for="competitor in competitors"
                  :key="competitor.id"
                  class="flex items-center justify-between px-3 py-2 text-secondary hover:bg-surface-hover hover:text-primary rounded-lg transition-all cursor-pointer"
                >
                  <span class="text-sm truncate">{{ competitor.name }}</span>
                  <span class="text-xs text-muted">{{ competitor.mentions }}</span>
                </div>
                <button
                  class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-secondary hover:bg-surface-hover hover:text-primary transition-all text-left"
                >
                  <Plus :size="16" />
                  <span class="text-sm">Add Competitor</span>
                </button>
              </div>
            </div>

            <!-- Tracking section -->
            <div>
              <button
                @click="toggleTracking"
                class="w-full flex items-center justify-between px-3 py-2 text-muted hover:text-primary transition-colors"
              >
                <div class="flex items-center gap-2">
                  <TrendingUp :size="16" />
                  <span class="text-xs font-semibold uppercase tracking-wider">Tracking</span>
                </div>
                <ChevronDown
                  :size="16"
                  class="transition-transform"
                  :class="{ 'rotate-180': !trackingExpanded }"
                />
              </button>
              <div v-show="trackingExpanded" class="mt-1 space-y-0.5">
                <div
                  v-for="keyword in trackedKeywords"
                  :key="keyword.id"
                  class="flex items-center justify-between px-3 py-2 text-secondary hover:bg-surface-hover hover:text-primary rounded-lg transition-all cursor-pointer"
                >
                  <span class="text-sm truncate">{{ keyword.keyword }}</span>
                  <span
                    class="text-xs"
                    :class="keyword.trend.startsWith('+') ? 'text-success' : 'text-error'"
                  >
                    {{ keyword.trend }}
                  </span>
                </div>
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
              class="w-9 h-9 rounded-full bg-strata-700/50 border border-strata-600/50 flex items-center justify-center overflow-hidden shrink-0"
            >
              <img :src="GeorgeAvatar" alt="User avatar" class="w-full h-full object-cover" />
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

    <!-- SHARED - Main content -->
    <main class="flex-1 overflow-y-auto bg-base scrollbar-hide">
      <div class="w-full min-h-full px-4 lg:px-8 pb-6 max-w-3xl mx-auto">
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
        <div class="lg:pl-12">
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
              :class="isNavActive(item.path) ? 'text-brand' : 'text-muted'"
            />
            <span
              v-if="getNavBadgeCount(item.path) > 0"
              class="absolute -top-1.5 -right-2 inline-flex h-4 min-w-[16px] items-center justify-center rounded-full bg-white/20 px-1 text-[9px] font-semibold text-white"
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
