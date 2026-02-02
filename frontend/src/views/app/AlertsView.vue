<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  Plus,
  Search,
  MoreVertical,
  ChevronRight,
  Pencil,
  Trash2,
  Pause,
  Play,
} from 'lucide-vue-next'
import AppLayout from '@/layouts/AppLayout.vue'
import CreateAlertModal from '@/components/alerts/CreateAlertModal.vue'
import ToastContainer from '@/components/ui/ToastContainer.vue'
import StackedSourceIcons from '@/components/ui/StackedSourceIcons.vue'
import DeliveryChannelIcons from '@/components/ui/DeliveryChannelIcons.vue'
import { useToast } from '@/composables/useToast'

const router = useRouter()

/**
 * Smart Alerts View
 * Monitor important mentions, keywords, and competitor activity
 */

// Mock alert data
const alerts = ref([
  {
    id: 1,
    name: 'SaaS Marketing Mentions',
    query: 'saas marketing tools',
    mode: 'keyword' as const,
    keywords: ['saas', 'marketing', 'tools'],
    sources: ['reddit', 'hackernews', 'producthunt'],
    channels: ['email'],
    frequency: 'daily' as const,
    nextAlert: '2026-02-02T09:00:00',
    status: 'active' as const,
    mentions: 24,
  },
  {
    id: 2,
    name: 'Competitor Activity',
    query: 'How does Ahrefs compare to Semrush?',
    mode: 'conversation' as const,
    keywords: [],
    sources: ['reddit', 'producthunt'],
    channels: ['email', 'whatsapp'],
    frequency: 'weekly' as const,
    nextAlert: '2026-02-03T09:00:00',
    status: 'active' as const,
    mentions: 12,
  },
  {
    id: 3,
    name: 'Product Launch Feedback',
    query: 'new product launch feedback',
    mode: 'keyword' as const,
    keywords: ['product', 'launch', 'feedback'],
    sources: ['reddit', 'hackernews'],
    channels: ['email', 'telegram'],
    frequency: 'daily' as const,
    nextAlert: '2026-02-02T17:00:00',
    status: 'paused' as const,
    mentions: 8,
  },
  {
    id: 4,
    name: 'AI Tools Discussion',
    query: 'What are the best AI productivity tools?',
    mode: 'conversation' as const,
    keywords: [],
    sources: ['reddit', 'hackernews'],
    channels: ['email'],
    frequency: 'daily' as const,
    nextAlert: '2026-02-02T10:00:00',
    status: 'active' as const,
    mentions: 45,
  },
  {
    id: 5,
    name: 'Customer Pain Points',
    query: 'customer pain points saas',
    mode: 'keyword' as const,
    keywords: ['customer', 'pain', 'points', 'saas'],
    sources: ['reddit', 'producthunt'],
    channels: ['email', 'whatsapp'],
    frequency: 'weekly' as const,
    nextAlert: '2026-02-04T09:00:00',
    status: 'active' as const,
    mentions: 18,
  },
  {
    id: 6,
    name: 'Startup Funding News',
    query: 'startup funding seed series',
    mode: 'keyword' as const,
    keywords: ['startup', 'funding', 'seed', 'series'],
    sources: ['hackernews', 'producthunt'],
    channels: ['telegram'],
    frequency: 'daily' as const,
    nextAlert: '2026-02-02T08:00:00',
    status: 'active' as const,
    mentions: 31,
  },
  {
    id: 7,
    name: 'Remote Work Trends',
    query: 'What are the latest remote work trends?',
    mode: 'conversation' as const,
    keywords: [],
    sources: ['reddit'],
    channels: ['email'],
    frequency: 'weekly' as const,
    nextAlert: '2026-02-05T09:00:00',
    status: 'paused' as const,
    mentions: 5,
  },
  {
    id: 8,
    name: 'Developer Tools Mentions',
    query: 'developer tools productivity',
    mode: 'keyword' as const,
    keywords: ['developer', 'tools', 'productivity'],
    sources: ['reddit', 'hackernews', 'producthunt'],
    channels: ['email', 'telegram'],
    frequency: 'daily' as const,
    nextAlert: '2026-02-02T12:00:00',
    status: 'active' as const,
    mentions: 52,
  },
  {
    id: 9,
    name: 'E-commerce Platform Reviews',
    query: 'best ecommerce platforms for small business',
    mode: 'keyword' as const,
    keywords: ['ecommerce', 'platform', 'small', 'business'],
    sources: ['reddit', 'producthunt'],
    channels: ['email', 'whatsapp'],
    frequency: 'weekly' as const,
    nextAlert: '2026-02-06T09:00:00',
    status: 'active' as const,
    mentions: 14,
  },
])

// Filter state
const filterTab = ref<'all' | 'active' | 'paused'>('all')
const searchQuery = ref('')

// Pagination state
const currentPage = ref(1)
const itemsPerPage = 3

// Filtered alerts (all matching filters)
const filteredAlerts = computed(() => {
  let filtered = alerts.value

  // Filter by status
  if (filterTab.value === 'active') {
    filtered = filtered.filter((a) => a.status === 'active')
  } else if (filterTab.value === 'paused') {
    filtered = filtered.filter((a) => a.status === 'paused')
  }

  // Filter by search query
  if (searchQuery.value.trim()) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(
      (a) =>
        a.name.toLowerCase().includes(query) ||
        a.query.toLowerCase().includes(query) ||
        a.keywords.some((k) => k.toLowerCase().includes(query)),
    )
  }

  return filtered
})

// Paginated alerts (only current page)
const paginatedAlerts = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  const end = start + itemsPerPage
  return filteredAlerts.value.slice(start, end)
})

// Total pages
const totalPages = computed(() => {
  return Math.ceil(filteredAlerts.value.length / itemsPerPage)
})

// Reset to page 1 when filters change
watch([filterTab, searchQuery], () => {
  currentPage.value = 1
})

// Pagination handlers
function nextPage() {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
  }
}

function prevPage() {
  if (currentPage.value > 1) {
    currentPage.value--
  }
}

function goToPage(page: number) {
  currentPage.value = page
}

// Stats
const activeCount = computed(() => alerts.value.filter((a) => a.status === 'active').length)
const totalMentions = computed(() => alerts.value.reduce((sum, a) => sum + a.mentions, 0))

// Modal state
const createAlertModalOpen = ref(false)
const { success: showSuccessToast } = useToast()

function handleCreateAlert() {
  createAlertModalOpen.value = true
}

function handleAlertCreated(alertConfig: any) {
  console.log('Alert created:', alertConfig)
  let nextAlertTime = ''
  if (alertConfig.frequency === 'daily') {
    nextAlertTime = `Tomorrow at ${alertConfig.time}`
  } else if (alertConfig.frequency === 'weekly') {
    nextAlertTime = `${alertConfig.day} at ${alertConfig.time}`
  }
  showSuccessToast('Alert Created Successfully!', `Next alert: ${nextAlertTime}`)
}

// Format date
function formatNextAlert(date: string) {
  const d = new Date(date)
  const today = new Date()
  const tomorrow = new Date(today)
  tomorrow.setDate(tomorrow.getDate() + 1)

  const timeStr = d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })

  if (d.toDateString() === today.toDateString()) {
    return `Today at ${timeStr}`
  } else if (d.toDateString() === tomorrow.toDateString()) {
    return `Tomorrow at ${timeStr}`
  } else {
    const dayStr = d.toLocaleDateString('en-US', {
      weekday: 'short',
      month: 'short',
      day: 'numeric',
    })
    return `${dayStr} at ${timeStr}`
  }
}

// Alert action menu state
const openMenuId = ref<number | null>(null)
const menuPositions = ref<Record<number, { top: number; left: number }>>({})

function toggleMenu(alertId: number, event: MouseEvent) {
  event.stopPropagation()

  if (openMenuId.value === alertId) {
    openMenuId.value = null
    return
  }

  const button = event.currentTarget as HTMLElement
  const rect = button.getBoundingClientRect()

  menuPositions.value[alertId] = {
    top: rect.bottom + 8,
    left: rect.right - 200, // 200px is menu width, align to right
  }

  openMenuId.value = alertId
}

function handleEdit(alertId: number) {
  console.log('Edit alert:', alertId)
  openMenuId.value = null
  showSuccessToast('Edit Alert', 'Opening edit modal...')
}

function handleDelete(alertId: number) {
  console.log('Delete alert:', alertId)
  openMenuId.value = null
  showSuccessToast('Delete Alert', 'Alert deleted successfully')
}

function handleTogglePause(alertId: number) {
  const alert = alerts.value.find((a) => a.id === alertId)
  if (alert) {
    const wasPaused = alert.status === 'paused'
    alert.status = wasPaused ? 'active' : 'paused'
    showSuccessToast(
      wasPaused ? 'Alert Resumed' : 'Alert Paused',
      wasPaused ? 'Alert is now active' : 'Alert notifications paused',
    )
  }
  openMenuId.value = null
}

function handleClickOutside(event: MouseEvent) {
  const target = event.target as HTMLElement
  if (!target.closest('.alert-menu')) {
    openMenuId.value = null
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})

// Navigate to alert detail view
function handleAlertClick(alertId: number) {
  router.push(`/app/alerts/${alertId}`)
}
</script>

<template>
  <AppLayout>
    <!-- Breadcrumbs -->
    <template #breadcrumbs>
      <div class="flex items-center gap-1.5 text-sm">
        <span class="text-primary font-medium">Smart Alerts</span>
      </div>
    </template>

    <!-- Main Content -->
    <div class="space-y-6 min-h-screen flex flex-col">
      <!-- Filter Bar -->
      <div class="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
        <!-- Tabs -->
        <div class="flex bg-strata-850 rounded-lg p-1 border-strata-800">
          <button
            @click="filterTab = 'all'"
            class="px-2 py-2 rounded-xl text-sm font-medium transition-all"
            :class="filterTab === 'all' ? 'bg-strata-800' : ''"
          >
            All
          </button>
          <button
            @click="filterTab = 'active'"
            class="px-2 py-2 rounded-xl text-sm font-medium transition-all"
            :class="filterTab === 'active' ? 'bg-strata-800' : ''"
          >
            Active
          </button>
          <button
            @click="filterTab = 'paused'"
            class="px-2 py-2 rounded-xl text-sm font-medium transition-all"
            :class="filterTab === 'paused' ? 'bg-strata-800' : ''"
          >
            Paused
          </button>
        </div>

        <!-- Search -->
        <div class="relative flex-1">
          <Search
            :size="16"
            class="absolute left-3 top-1/2 -translate-y-1/2 text-tertiary pointer-events-none"
          />
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search alerts..."
            class="w-full pl-10 pr-4 py-2.5 bg-strata-850 border border-strata-800 rounded-2xl text-sm text-primary placeholder-tertiary focus:outline-none focus:border-strata-700 transition-colors"
          />
        </div>
      </div>

      <!-- Info Bar - Below Search -->
      <div
        v-if="filteredAlerts.length > 0"
        class="flex items-center justify-between px-4 py-3 bg-strata-850 border border-strata-800 rounded-xl"
      >
        <div class="flex items-center gap-4 text-xs text-secondary">
          <span>{{ activeCount }} active {{ activeCount === 1 ? 'alert' : 'alerts' }}</span>
          <span class="text-tertiary">•</span>
          <span>{{ totalMentions }} total mentions</span>
          <span class="text-tertiary">•</span>
          <span>Page {{ currentPage }} of {{ totalPages }}</span>
        </div>
        <button
          @click="router.push('/app/alerts/all')"
          class="flex items-center gap-1 text-xs text-secondary hover:text-primary transition-colors"
        >
          <span>View all</span>
          <ChevronRight :size="14" />
        </button>
      </div>

      <!-- Alert List -->
      <div v-if="filteredAlerts.length > 0" class="flex-1 flex flex-col">
        <div class="flex-1">
          <div
            v-for="(alert, index) in paginatedAlerts"
            :key="alert.id"
            class="group relative py-5 border-b border-subtle transition-all duration-200 hover:bg-elevated/30 cursor-pointer"
            :class="{ 'border-b-0': index === paginatedAlerts.length - 1 }"
            @click="handleAlertClick(alert.id)"
          >
            <div class="flex items-start justify-between gap-4">
              <!-- Status Indicator + Name -->
              <div class="flex items-center gap-3 flex-1 min-w-0">
                <!-- Pulsing Status Indicator with Ripple -->
                <div class="relative shrink-0 mt-1">
                  <!-- Ripple effect for active alerts -->
                  <div
                    v-if="alert.status === 'active'"
                    class="absolute inset-0 rounded-full bg-mint animate-ping opacity-75"
                  ></div>
                  <div
                    class="relative w-2 h-2 rounded-full"
                    :class="alert.status === 'active' ? 'bg-mint' : 'bg-yellow-500'"
                  ></div>
                </div>
                <h3 class="text-sm font-semibold text-primary truncate">{{ alert.name }}</h3>
              </div>

              <!-- Actions Menu -->
              <div class="relative alert-menu shrink-0">
                <button
                  @click="toggleMenu(alert.id, $event)"
                  class="opacity-0 group-hover:opacity-100 p-2 hover:bg-strata-800 rounded-lg transition-all text-tertiary hover:text-primary"
                  :class="{ 'opacity-100 bg-strata-800': openMenuId === alert.id }"
                >
                  <MoreVertical :size="16" />
                </button>

                <!-- Dropdown Menu -->
                <Teleport to="body">
                  <div
                    v-if="openMenuId === alert.id"
                    class="alert-menu fixed w-48 bg-elevated border border-strata-700 rounded-xl shadow-2xl overflow-hidden z-100"
                    :style="{
                      top: `${menuPositions[alert.id]?.top}px`,
                      left: `${menuPositions[alert.id]?.left}px`,
                    }"
                  >
                    <div class="p-1.5">
                      <!-- Edit -->
                      <button
                        @click.stop="handleEdit(alert.id)"
                        class="w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all hover:bg-strata-700 text-secondary hover:text-primary"
                      >
                        <Pencil :size="16" class="shrink-0" />
                        <span class="text-sm font-medium">Edit</span>
                      </button>

                      <!-- Pause/Resume -->
                      <button
                        @click.stop="handleTogglePause(alert.id)"
                        class="w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all hover:bg-strata-700 text-secondary hover:text-primary"
                      >
                        <component
                          :is="alert.status === 'active' ? Pause : Play"
                          :size="16"
                          class="shrink-0"
                        />
                        <span class="text-sm font-medium">
                          {{ alert.status === 'active' ? 'Pause' : 'Resume' }}
                        </span>
                      </button>

                      <!-- Delete -->
                      <button
                        @click.stop="handleDelete(alert.id)"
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

            <!-- Row 1: Keywords (pills) or Query text -->
            <div class="mb-3 pl-5">
              <!-- Keyword Mode: Pills -->
              <div v-if="alert.mode === 'keyword'" class="flex flex-wrap gap-2">
                <span
                  v-for="(keyword, idx) in alert.keywords"
                  :key="idx"
                  class="inline-flex items-center px-2.5 py-1 bg-strata-800 border border-strata-700 text-primary text-xs font-medium rounded-2xl"
                >
                  {{ keyword }}
                </span>
              </div>

              <!-- Conversation Mode: Query Text -->
              <p v-else class="text-sm text-secondary italic line-clamp-2">"{{ alert.query }}"</p>
            </div>

            <!-- Row 2: Sources -->
            <div class="mb-3 pl-5 flex items-center gap-2">
              <!-- <span class="text-xs text-muted shrink-0">Sources:</span> -->
              <StackedSourceIcons :sources="alert.sources" size="sm" />
            </div>

            <!-- Row 3: Channels -->
            <div class="mb-3 pl-5 flex items-center gap-2">
              <!-- <span class="text-xs text-muted shrink-0">Channels:</span> -->
              <DeliveryChannelIcons :channels="alert.channels" size="sm" />
            </div>

            <!-- Row 4: Metadata -->
            <div class="pl-5 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted">
              <span class="capitalize">{{ alert.frequency }}</span>
              <span class="text-tertiary">•</span>
              <span>{{ alert.mentions }} mentions</span>
              <span class="text-tertiary">•</span>
              <span>{{ formatNextAlert(alert.nextAlert) }}</span>
            </div>
          </div>
        </div>

        <!-- Pagination Controls -->
        <div
          v-if="totalPages > 1"
          class="sticky bottom-0 z-10 bg-base/95 backdrop-blur-sm border-t border-strata-800 flex items-center justify-center gap-2 py-4 mt-auto -mx-4 lg:-mx-8 px-4 lg:px-8"
        >
          <button
            @click="prevPage"
            :disabled="currentPage === 1"
            class="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
            :class="
              currentPage === 1
                ? 'text-tertiary cursor-not-allowed'
                : 'text-secondary hover:text-primary hover:bg-strata-800'
            "
          >
            Previous
          </button>

          <div class="flex items-center gap-1">
            <button
              v-for="page in totalPages"
              :key="page"
              @click="goToPage(page)"
              class="w-8 h-8 rounded-lg text-sm font-medium transition-all"
              :class="
                currentPage === page
                  ? 'bg-mint text-strata-950'
                  : 'text-secondary hover:text-primary hover:bg-strata-800'
              "
            >
              {{ page }}
            </button>
          </div>

          <button
            @click="nextPage"
            :disabled="currentPage === totalPages"
            class="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
            :class="
              currentPage === totalPages
                ? 'text-tertiary cursor-not-allowed'
                : 'text-secondary hover:text-primary hover:bg-strata-800'
            "
          >
            Next
          </button>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="flex-1 flex flex-col items-center justify-center py-16 px-4 text-center">
        <div
          class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4"
        >
          <Plus :size="24" class="text-tertiary" />
        </div>
        <h3 class="text-base font-medium text-primary mb-1">
          {{ searchQuery ? 'No alerts found' : 'No alerts yet' }}
        </h3>
        <p class="text-sm text-secondary mb-6 max-w-sm">
          {{
            searchQuery
              ? 'Try adjusting your search query'
              : 'Create your first alert to get notified about important mentions'
          }}
        </p>
        <button
          v-if="!searchQuery"
          @click="handleCreateAlert"
          class="flex items-center gap-2 px-4 py-2 bg-mint hover:bg-mint-dim text-strata-950 rounded-full transition-all text-sm font-semibold shadow-lg shadow-mint/20"
        >
          <Plus :size="16" />
          <span>Create Alert</span>
        </button>
      </div>
    </div>

    <!-- Toast Notifications -->
    <ToastContainer />
  </AppLayout>
</template>
