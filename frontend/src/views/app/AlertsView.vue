<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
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
import FeatureAccessNotice from '@/components/billing/FeatureAccessNotice.vue'
import DeliveryChannelIcons from '@/components/ui/DeliveryChannelIcons.vue'
import { useToast } from '@/composables/useToast'
import { formatNextAlert } from '@/utils/alerts'
import { useAlertsStore } from '@/stores/alerts'
import { useAuthStore } from '@/stores/auth'
import { isApiError } from '@/types/api'
import type { Alert, AlertUpdate } from '@/types/alert'
import { trackEngagementEvent } from '@/services/engagement'
import { isBillingErrorCode } from '@/utils/billingAccess'

const router = useRouter()
const alertsStore = useAlertsStore()
const authStore = useAuthStore()
const ALERTS_VIEW_STATE_KEY = 'mintmine-alerts-view-state'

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
  return channels
}

// Filter state
const filterTab = ref<'all' | 'active' | 'paused' | 'once-off'>('all')
const searchQuery = ref('')

// Filtered alerts
const filteredAlerts = computed(() => {
  let filtered = alertsStore.alerts

  if (filterTab.value === 'active') {
    filtered = filtered.filter((a) => a.enabled && !a.is_once_off)
  } else if (filterTab.value === 'paused') {
    filtered = filtered.filter((a) => !a.enabled && !a.is_once_off)
  } else if (filterTab.value === 'once-off') {
    filtered = filtered.filter((a) => a.is_once_off)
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

// Pagination
const PAGE_SIZE_OPTIONS = [5, 10] as const
const itemsPerPage = ref<(typeof PAGE_SIZE_OPTIONS)[number]>(5)
const currentPage = ref(1)
const totalPages = computed(() =>
  Math.max(1, Math.ceil(filteredAlerts.value.length / itemsPerPage.value)),
)
const paginatedAlerts = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage.value
  return filteredAlerts.value.slice(start, start + itemsPerPage.value)
})
const pageStart = computed(() =>
  filteredAlerts.value.length === 0 ? 0 : (currentPage.value - 1) * itemsPerPage.value + 1,
)
const pageEnd = computed(() =>
  Math.min(currentPage.value * itemsPerPage.value, filteredAlerts.value.length),
)

function goToPage(page: number) {
  const clamped = Math.max(1, Math.min(totalPages.value, page))
  currentPage.value = clamped
}

function nextPage() {
  goToPage(currentPage.value + 1)
}

function prevPage() {
  goToPage(currentPage.value - 1)
}

function handleItemsPerPageChange(size: (typeof PAGE_SIZE_OPTIONS)[number]) {
  if (itemsPerPage.value === size) return
  itemsPerPage.value = size
  currentPage.value = 1
}

watch([filterTab, searchQuery, itemsPerPage], () => {
  currentPage.value = 1
})

watch(
  () => filteredAlerts.value.length,
  () => {
    if (currentPage.value > totalPages.value) {
      currentPage.value = 1
    }
  },
)

function persistViewState() {
  const state = {
    filterTab: filterTab.value,
    searchQuery: searchQuery.value,
    currentPage: currentPage.value,
    itemsPerPage: itemsPerPage.value,
  }
  localStorage.setItem(ALERTS_VIEW_STATE_KEY, JSON.stringify(state))
}

function restoreViewState() {
  const raw = localStorage.getItem(ALERTS_VIEW_STATE_KEY)
  if (!raw) return

  try {
    const parsed = JSON.parse(raw) as {
      filterTab?: string
      searchQuery?: string
      currentPage?: number
      itemsPerPage?: number
    }

    const validTabs = new Set(['all', 'active', 'paused', 'once-off'])
    if (parsed.filterTab && validTabs.has(parsed.filterTab)) {
      filterTab.value = parsed.filterTab as 'all' | 'active' | 'paused' | 'once-off'
    }
    if (typeof parsed.searchQuery === 'string') {
      searchQuery.value = parsed.searchQuery
    }
    if (typeof parsed.currentPage === 'number' && parsed.currentPage > 0) {
      currentPage.value = Math.max(1, Math.floor(parsed.currentPage))
    }
    if (parsed.itemsPerPage === 5 || parsed.itemsPerPage === 10) {
      itemsPerPage.value = parsed.itemsPerPage
    }
  } catch {
    // Ignore malformed persisted state.
  }
}

watch([filterTab, searchQuery, currentPage, itemsPerPage], persistViewState)

// Stats
const activeCount = computed(
  () => alertsStore.alerts.filter((a) => a.enabled && !a.is_once_off).length,
)
const totalMentions = computed(() =>
  alertsStore.alerts.reduce((sum, a) => sum + a.total_results_sent, 0),
)

// Modal state
const alertModalOpen = ref(false)
const editAlert = ref<Alert | undefined>(undefined) // undefined = create mode, Alert = edit mode
const { success: showSuccessToast, error: showErrorToast } = useToast()
const isBillingGated = computed(() => authStore.billingGateRequired)

function shouldSuppressBillingToast(error: unknown): boolean {
  return isApiError(error) && isBillingErrorCode(error.code)
}

async function handleAlertUpdated(alertId: string, payload: AlertUpdate) {
  try {
    await alertsStore.update(alertId, payload)
    showSuccessToast('Alert Updated', 'Changes saved successfully')
  } catch (e: unknown) {
    if (shouldSuppressBillingToast(e)) return
    showErrorToast('Failed to update alert', e instanceof Error ? e.message : 'Unknown error')
  }
}

// Format date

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
  const alert = alertsStore.alerts.find((a) => a.id === alertId)
  if (alert) {
    editAlert.value = alert
    alertModalOpen.value = true
  }
}

async function handleDelete(alertId: string) {
  openMenuId.value = null
  try {
    await alertsStore.remove(alertId)
    showSuccessToast('Alert Deleted', 'Alert deleted successfully')
  } catch (e: unknown) {
    if (shouldSuppressBillingToast(e)) return
    showErrorToast('Failed to delete alert', e instanceof Error ? e.message : 'Unknown error')
  }
}

async function handleTogglePause(alertId: string) {
  const alert = alertsStore.alerts.find((a) => a.id === alertId)
  if (!alert) return
  if (alert.is_once_off) {
    showErrorToast('Action unavailable', 'Once-off runs cannot be paused or resumed')
    return
  }
  openMenuId.value = null
  try {
    await alertsStore.update(alertId, { enabled: !alert.enabled })
    showSuccessToast(
      alert.enabled ? 'Alert Paused' : 'Alert Resumed',
      alert.enabled ? 'Alert notifications paused' : 'Alert is now active',
    )
  } catch (e: unknown) {
    if (shouldSuppressBillingToast(e)) return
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
  restoreViewState()
  if (!isBillingGated.value) {
    void alertsStore.fetchAlerts()
  }
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})

watch(
  () => isBillingGated.value,
  (billingGateRequired) => {
    if (!billingGateRequired && alertsStore.alerts.length === 0 && !alertsStore.loading) {
      void alertsStore.fetchAlerts()
    }
  },
)

function handleAlertClick(alertId: string) {
  trackEngagementEvent({
    event_name: 'ui.open_alert',
    source: 'web',
    platform: 'web',
    entity_type: 'alert',
    entity_id: alertId,
  })
  router.push(`/home/alerts/${alertId}`)
}

function nextRunLabel(alert: Alert): string {
  if (alert.is_once_off) return 'Once-off'
  return alert.enabled ? formatNextAlert(alert.next_run_at) : 'Paused'
}
</script>

<template>
  <AppLayout>
    <!-- Breadcrumbs -->
    <template #breadcrumbs>
      <span class="text-primary font-medium text-sm">Smart Alerts</span>
    </template>

    <!-- Main Content -->
    <div class="flex flex-col min-h-full">
      <FeatureAccessNotice
        v-if="isBillingGated"
        eyebrow="Alerts access"
        title="Turn searches into live alerts."
        description="Browse the alerts workspace now. Creating alerts, resuming paused monitors, and loading fresh run activity requires an active plan."
        intent="alerts"
        :highlights="[
          'Realtime monitoring unlocks immediately once billing is active.',
          'Builder and Pro set how many active alerts you can run at once.',
          'Existing alert history stays ready for reactivation.',
        ]"
      />

      <template v-else>
      <!-- Filter Bar (sticky below breadcrumbs) -->
      <div
        class="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 sticky top-16 z-[9] bg-base pb-4"
      >
        <!-- Tabs -->
        <div class="inline-flex w-fit bg-strata-900/70 rounded-xl p-1 border border-strata-800">
          <button
            @click="filterTab = 'all'"
            class="px-3 py-2 rounded-lg text-sm font-medium transition-all"
            :class="
              filterTab === 'all'
                ? 'bg-strata-800 text-primary'
                : 'text-tertiary hover:text-primary'
            "
          >
            All
          </button>
          <button
            @click="filterTab = 'active'"
            class="px-3 py-2 rounded-lg text-sm font-medium transition-all"
            :class="
              filterTab === 'active'
                ? 'bg-strata-800 text-primary'
                : 'text-tertiary hover:text-primary'
            "
          >
            Active
          </button>
          <button
            @click="filterTab = 'paused'"
            class="px-3 py-2 rounded-lg text-sm font-medium transition-all"
            :class="
              filterTab === 'paused'
                ? 'bg-strata-800 text-primary'
                : 'text-tertiary hover:text-primary'
            "
          >
            Paused
          </button>
          <button
            @click="filterTab = 'once-off'"
            class="px-3 py-2 rounded-lg text-sm font-medium transition-all"
            :class="
              filterTab === 'once-off'
                ? 'bg-strata-800 text-primary'
                : 'text-tertiary hover:text-primary'
            "
          >
            Once-off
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
            class="w-full pl-10 pr-4 py-3 bg-strata-850 border border-strata-800 rounded-xl text-sm text-primary placeholder-tertiary focus:outline-none focus:border-strata-700 transition-colors"
          />
        </div>
      </div>

      <!-- Loading skeleton -->
      <div v-if="alertsStore.loading" class="mt-4">
        <div class="h-11 shimmer rounded-xl" />
        <div class="mt-4 rounded-2xl border border-strata-800 bg-strata-900/40 overflow-hidden">
          <div class="px-4 py-3 border-b border-strata-800 flex items-center gap-6">
            <div class="h-3 w-24 shimmer rounded" />
            <div class="h-3 w-24 shimmer rounded hidden xl:block" />
            <div class="h-3 w-20 shimmer rounded hidden xl:block" />
            <div class="h-3 w-16 shimmer rounded" />
          </div>
          <div class="divide-y divide-strata-800">
            <div v-for="i in 5" :key="i" class="px-4 py-4 flex items-center gap-6">
              <div class="flex items-center gap-3 min-w-0 flex-1">
                <div class="w-2 h-2 rounded-full shimmer shrink-0" />
                <div class="h-4 w-40 shimmer rounded" />
              </div>
              <div class="h-4 w-20 shimmer rounded hidden xl:block" />
              <div class="h-4 w-16 shimmer rounded hidden xl:block" />
              <div class="h-5 w-16 shimmer rounded-2xl" />
            </div>
          </div>
        </div>
      </div>

      <!-- Alerts present -->
      <template v-else-if="filteredAlerts.length > 0">
        <!-- Info Bar -->
        <div
          class="mt flex items-center justify-between px-4 py-3 bg-strata-850 border border-strata-800 rounded-xl"
        >
          <div class="flex items-center gap-4 text-xs text-secondary">
            <span>{{ activeCount }} active {{ activeCount === 1 ? 'alert' : 'alerts' }}</span>
            <span class="text-tertiary">•</span>
            <span>{{ totalMentions }} total mentions</span>
          </div>
          <button
            @click="router.push('/home/alerts/all')"
            class="flex items-center gap-1 text-xs text-secondary hover:text-primary transition-colors"
          >
            <span>View all</span>
            <ChevronRight :size="14" />
          </button>
        </div>

        <!-- Alert Table -->
        <div class="mt-4 flex-1">
          <div class="rounded-2xl border border-strata-800 bg-strata-900/40 overflow-hidden">
            <div class="overflow-x-auto">
              <table class="min-w-full text-sm table-fixed">
                <thead
                  class="border-b border-secondary bg-elevated text-[14px] uppercase tracking-wide text-tertiary"
                >
                  <tr>
                    <th
                      class="px-4 py-3 text-left font-medium w-[180px] max-w-[180px] sm:w-[220px] sm:max-w-[220px] lg:w-[260px] lg:max-w-[260px]"
                    >
                      Alert
                    </th>
                    <th class="px-4 py-3 text-left font-medium hidden xl:table-cell">Next Run</th>
                    <th class="px-4 py-3 text-left font-medium hidden xl:table-cell">Mentions</th>
                    <th class="px-3 py-3 text-right font-medium w-14">Actions</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-strata-800">
                  <tr
                    v-for="alert in paginatedAlerts"
                    :key="alert.id"
                    class="group transition-all hover:bg-strata-800/50 cursor-pointer"
                    @click="handleAlertClick(alert.id)"
                  >
                    <td
                      class="relative px-4 py-4 w-[180px] max-w-[180px] sm:w-[220px] sm:max-w-[220px] lg:w-[260px] lg:max-w-[260px]"
                    >
                      <div class="pl-3 flex items-start min-w-0">
                        <div class="min-w-0 flex-1 space-y-1">
                          <div class="flex items-center gap-2 min-w-0">
                            <div class="relative shrink-0">
                              <div
                                v-if="alert.enabled && !alert.is_once_off"
                                class="absolute inset-0 rounded-full bg-mint/60 animate-ping opacity-100"
                              ></div>
                              <div
                                class="relative w-2 h-2 rounded-full"
                                :class="
                                  alert.is_once_off
                                    ? 'bg-slate-400'
                                    : alert.enabled
                                      ? 'bg-mint'
                                      : 'bg-yellow-500'
                                "
                              ></div>
                            </div>
                            <div class="text-[15.5px] font-semibold truncate">
                              {{ alert.name }}
                            </div>
                          </div>
                          <div class="pl-4 space-y-1">
                            <div class="truncate text-[15px] text-secondary">
                              {{
                                alert.mode === 'keyword'
                                  ? deriveKeywords(alert).join('; ')
                                  : alert.query
                              }}
                            </div>
                            <div class="flex items-center gap-2 max-w-full overflow-hidden">
                              <!-- <StackedSourceIcons :sources="alert.sources" size="sm" /> -->
                            </div>
                            <div class="flex items-center gap-2 max-w-full overflow-hidden">
                              <DeliveryChannelIcons :channels="deriveChannels(alert)" size="sm" />
                            </div>
                          </div>
                        </div>
                      </div>
                    </td>
                    <td class="px-4 py-4 hidden xl:table-cell">
                      <div class="text-xs text-secondary">
                        {{ nextRunLabel(alert) }}
                      </div>
                    </td>
                    <td class="px-4 py-4 hidden xl:table-cell">
                      <div class="text-xs text-secondary">{{ alert.total_results_sent }}</div>
                    </td>
                    <td class="px-3 py-4 text-right w-14">
                      <div class="relative alert-menu inline-flex">
                        <button
                          @click="toggleMenu(alert.id, $event)"
                          class="p-2 hover:bg-strata-800 rounded-lg transition-all text-tertiary hover:text-primary"
                          :class="{ 'bg-strata-800 text-primary': openMenuId === alert.id }"
                        >
                          <MoreVertical :size="16" />
                        </button>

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
                              <button
                                v-if="!alert.is_once_off"
                                @click.stop="handleEdit(alert.id)"
                                class="w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all hover:bg-strata-700 text-secondary hover:text-primary"
                              >
                                <Pencil :size="16" class="shrink-0" />
                                <span class="text-sm font-medium">Edit</span>
                              </button>

                              <button
                                v-if="!alert.is_once_off"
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
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Pagination -->
          <div
            class="mt-4 flex flex-col items-start justify-between gap-3 text-sm text-secondary sm:flex-row sm:items-center"
          >
            <div>Showing {{ pageStart }}–{{ pageEnd }} of {{ filteredAlerts.length }}</div>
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
        </div>
      </template>

      <!-- Empty State -->
      <div
        v-else
        class="mt-6 flex-1 flex flex-col items-center justify-center py-16 px-4 text-center"
      >
        <div
          class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4"
        >
          <Search :size="24" class="text-tertiary" />
        </div>
        <h3 class="text-base font-medium text-primary mb-1">
          {{ searchQuery ? 'No alerts found' : 'No alerts yet' }}
        </h3>
        <p class="text-sm text-secondary mb-6 max-w-sm">
          {{
            searchQuery
              ? 'Try adjusting your search query'
              : 'Start in Search, run a query, then create an alert from that search to ensure enough volume and relevance.'
          }}
        </p>
        <button
          v-if="!searchQuery"
          @click="router.push('/home/search')"
          class="inline-flex items-center gap-2 rounded-2xl bg-[var(--action-primary-bg)] px-4 py-2.5 text-sm font-semibold text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)]"
        >
          <Search :size="16" />
          <span>Go to Search</span>
        </button>
      </div>
      </template>
    </div>

    <!-- Create / Edit Alert Modal -->
    <CreateAlertModal
      :open="alertModalOpen"
      :alert="editAlert"
      mode="keyword"
      :query="editAlert?.query ?? ''"
      :keywords="editAlert ? deriveKeywords(editAlert) : []"
      :sources="editAlert?.sources ?? []"
      @close="alertModalOpen = false"
      @update="handleAlertUpdated"
    />
  </AppLayout>
</template>
