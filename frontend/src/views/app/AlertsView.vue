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
import { useAlertsStore } from '@/stores/alerts'
import type { Alert } from '@/types/alert'

const router = useRouter()
const alertsStore = useAlertsStore()

// Derive keywords from the semicolon-separated query for keyword-mode alerts
function deriveKeywords(alert: Alert): string[] {
  if (alert.mode !== 'keyword') return []
  return alert.query
    .split(';')
    .map((k) => k.trim())
    .filter(Boolean)
}

// Derive delivery channels from enabled flags
function deriveChannels(alert: Alert): string[] {
  const channels: string[] = []
  if (alert.email_enabled) channels.push('email')
  if (alert.telegram_enabled) channels.push('telegram')
  if (alert.whatsapp_enabled) channels.push('whatsapp')
  return channels
}

// Filter state
const filterTab = ref<'all' | 'active' | 'paused'>('all')
const searchQuery = ref('')

// Pagination state
const currentPage = ref(1)
const itemsPerPage = 3

// Filtered alerts
const filteredAlerts = computed(() => {
  let filtered = alertsStore.alerts

  if (filterTab.value === 'active') {
    filtered = filtered.filter((a) => a.enabled)
  } else if (filterTab.value === 'paused') {
    filtered = filtered.filter((a) => !a.enabled)
  }

  if (searchQuery.value.trim()) {
    const q = searchQuery.value.toLowerCase()
    filtered = filtered.filter(
      (a) =>
        a.name.toLowerCase().includes(q) ||
        a.query.toLowerCase().includes(q) ||
        deriveKeywords(a).some((k) => k.toLowerCase().includes(q)),
    )
  }

  return filtered
})

const paginatedAlerts = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  return filteredAlerts.value.slice(start, start + itemsPerPage)
})

const totalPages = computed(() => Math.ceil(filteredAlerts.value.length / itemsPerPage))

watch([filterTab, searchQuery], () => {
  currentPage.value = 1
})

function nextPage() {
  if (currentPage.value < totalPages.value) currentPage.value++
}

function prevPage() {
  if (currentPage.value > 1) currentPage.value--
}

function goToPage(page: number) {
  currentPage.value = page
}

// Stats
const activeCount = computed(() => alertsStore.alerts.filter((a) => a.enabled).length)
const totalMentions = computed(() =>
  alertsStore.alerts.reduce((sum, a) => sum + a.total_results_sent, 0),
)

// Modal state
const createAlertModalOpen = ref(false)
const { success: showSuccessToast, error: showErrorToast } = useToast()

function handleCreateAlert() {
  createAlertModalOpen.value = true
}

async function handleAlertCreated(payload: any) {
  try {
    await alertsStore.create(payload)
    showSuccessToast('Alert Created', 'Your new alert is now active')
  } catch (e: unknown) {
    showErrorToast('Failed to create alert', e instanceof Error ? e.message : 'Unknown error')
  }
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
const openMenuId = ref<string | null>(null)
const menuPositions = ref<Record<string, { top: number; left: number }>>({})

function toggleMenu(alertId: string, event: MouseEvent) {
  event.stopPropagation()

  if (openMenuId.value === alertId) {
    openMenuId.value = null
    return
  }

  const button = event.currentTarget as HTMLElement
  const rect = button.getBoundingClientRect()

  menuPositions.value[alertId] = {
    top: rect.bottom + 8,
    left: rect.right - 200,
  }

  openMenuId.value = alertId
}

function handleEdit(alertId: string) {
  openMenuId.value = null
  showSuccessToast('Edit Alert', 'Opening edit modal...')
}

async function handleDelete(alertId: string) {
  openMenuId.value = null
  try {
    await alertsStore.remove(alertId)
    showSuccessToast('Alert Deleted', 'Alert deleted successfully')
  } catch (e: unknown) {
    showErrorToast('Failed to delete alert', e instanceof Error ? e.message : 'Unknown error')
  }
}

async function handleTogglePause(alertId: string) {
  const alert = alertsStore.alerts.find((a) => a.id === alertId)
  if (!alert) return
  openMenuId.value = null
  try {
    await alertsStore.update(alertId, { enabled: !alert.enabled })
    showSuccessToast(
      alert.enabled ? 'Alert Paused' : 'Alert Resumed',
      alert.enabled ? 'Alert notifications paused' : 'Alert is now active',
    )
  } catch (e: unknown) {
    showErrorToast('Failed to update alert', e instanceof Error ? e.message : 'Unknown error')
  }
}

function handleClickOutside(event: MouseEvent) {
  const target = event.target as HTMLElement
  if (!target.closest('.alert-menu')) {
    openMenuId.value = null
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  alertsStore.fetchAlerts()
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})

function handleAlertClick(alertId: string) {
  router.push(`/app/alerts/${alertId}`)
}
</script>

<template>
  <AppLayout>
    <!-- Breadcrumbs -->
    <template #breadcrumbs>
      <div class="flex items-center justify-between gap-1.5 text-sm flex-1">
        <span class="text-primary font-medium">Smart Alerts</span>
        <button
          @click="handleCreateAlert"
          class="flex items-center gap-1.5 px-3 py-1.5 bg-mint hover:bg-mint-dim text-strata-950 rounded-full transition-all text-xs font-semibold shadow-sm shadow-mint/20"
        >
          <Plus :size="14" />
          <span>New Alert</span>
        </button>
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

      <!-- Loading skeleton -->
      <div v-if="alertsStore.loading" class="space-y-4">
        <div class="h-12 bg-strata-850 rounded-xl animate-pulse" />
        <div class="h-32 bg-strata-850 rounded-xl animate-pulse" />
        <div class="h-32 bg-strata-850 rounded-xl animate-pulse" />
      </div>

      <!-- Alerts present -->
      <template v-else-if="filteredAlerts.length > 0">
        <!-- Info Bar -->
        <div class="flex items-center justify-between px-4 py-3 bg-strata-850 border border-strata-800 rounded-xl">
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
        <div class="flex-1 flex flex-col">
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
                  <div
                    v-if="alert.enabled"
                    class="absolute inset-0 rounded-full bg-mint animate-ping opacity-75"
                  ></div>
                  <div
                    class="relative w-2 h-2 rounded-full"
                    :class="alert.enabled ? 'bg-mint' : 'bg-yellow-500'"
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
                          :is="alert.enabled ? Pause : Play"
                          :size="16"
                          class="shrink-0"
                        />
                        <span class="text-sm font-medium">
                          {{ alert.enabled ? 'Pause' : 'Resume' }}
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
              <div v-if="alert.mode === 'keyword'" class="flex flex-wrap gap-2">
                <span
                  v-for="(keyword, idx) in deriveKeywords(alert)"
                  :key="idx"
                  class="inline-flex items-center px-2.5 py-1 bg-strata-800 border border-strata-700 text-primary text-xs font-medium rounded-2xl"
                >
                  {{ keyword }}
                </span>
              </div>
              <p v-else class="text-sm text-secondary italic line-clamp-2">"{{ alert.query }}"</p>
            </div>

            <!-- Row 2: Sources -->
            <div class="mb-3 pl-5 flex items-center gap-2">
              <StackedSourceIcons :sources="alert.sources" size="sm" />
            </div>

            <!-- Row 3: Channels -->
            <div class="mb-3 pl-5 flex items-center gap-2">
              <DeliveryChannelIcons :channels="deriveChannels(alert)" size="sm" />
            </div>

            <!-- Row 4: Metadata -->
            <div class="pl-5 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted">
              <span class="capitalize">{{ alert.frequency }}</span>
              <span class="text-tertiary">•</span>
              <span>{{ alert.total_results_sent }} mentions</span>
              <span class="text-tertiary">•</span>
              <span>{{ formatNextAlert(alert.next_run_at) }}</span>
            </div>
          </div>
        </div>

        <!-- Pagination Controls -->
        <div
          v-if="totalPages > 1"
          class="sticky bottom-0 z-10 bg-base/95 backdrop-blur-sm border-t border-strata-800 flex items-center justify-center gap-2 py-4 mt-auto -mx-4 lg:-ml-20 lg:-mr-8 px-4 lg:px-8"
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
      </template>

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

    <!-- Create Alert Modal -->
    <CreateAlertModal
      :open="createAlertModalOpen"
      mode="keyword"
      query=""
      :keywords="[]"
      :sources="[]"
      @close="createAlertModalOpen = false"
      @create="handleAlertCreated"
    />

    <!-- Toast Notifications -->
    <ToastContainer />
  </AppLayout>
</template>
