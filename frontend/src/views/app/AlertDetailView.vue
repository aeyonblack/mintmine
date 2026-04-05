<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch, provide } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  PanelRight,
  Trash2,
  ChevronRight,
  CheckCircle,
  XCircle,
  Clock,
  Eraser,
} from 'lucide-vue-next'
import AppLayout from '@/layouts/AppLayout.vue'
import FeatureAccessNotice from '@/components/billing/FeatureAccessNotice.vue'
import SearchCanvasPanel from '@/components/search/SearchCanvasPanel.vue'
import StackedSourceIcons from '@/components/ui/StackedSourceIcons.vue'
import { useToast } from '@/composables/useToast'
import { useThreadDetail } from '@/composables/useThreadDetail'
import { useAlertsStore } from '@/stores/alerts'
import { useAuthStore } from '@/stores/auth'
import { isApiError } from '@/types/api'
import type { AlertRun } from '@/types/alert'
import { isBillingErrorCode } from '@/utils/billingAccess'

const route = useRoute()
const router = useRouter()
const { success: showSuccessToast, error: showErrorToast } = useToast()
const alertsStore = useAlertsStore()
const authStore = useAuthStore()
const isBillingGated = computed(() => authStore.billingGateRequired)

// Get alert ID from route
const alertId = computed(() => route.params.id as string)
const isAllAlerts = computed(() => alertId.value === 'all')

// Derived display state
const displayAlert = computed(() => alertsStore.currentAlert)
const runs = computed(() => alertsStore.currentRuns)

// Keywords derived from query (semicolon-separated)
const keywords = computed(() => {
  if (!displayAlert.value || displayAlert.value.mode !== 'keyword') return []
  return displayAlert.value.query
    .split(';')
    .map((k) => k.trim())
    .filter(Boolean)
})

// Thread detail composable
const {
  threadDetail,
  isLoading: isThreadLoading,
  error: threadError,
  isThreadViewActive,
  closeThreadView,
  retry: retryThreadFetch,
} = useThreadDetail()

// Canvas state
const canvasOpen = ref(false)
const canvasWidth = ref(50)
const windowWidth = ref(window.innerWidth)
const activeTab = ref('trends')

const canvasTabs = [
  { id: 'trends', label: 'Trends' },
  { id: 'sources', label: 'Sources' },
  { id: 'keywords', label: 'Keywords' },
]

// Provide empty search results for canvas panel (no result-level data from runs endpoint)
provide(
  'searchResults',
  computed(() => []),
)
provide(
  'totalResults',
  computed(() => runs.value.reduce((s, r) => s + r.results_found, 0)),
)
provide(
  'searchQuery',
  computed(() => displayAlert.value?.query ?? ''),
)
provide('threadDetail', threadDetail)
provide('isThreadViewActive', isThreadViewActive)
provide('isThreadLoading', isThreadLoading)
provide('threadError', threadError)

// Breadcrumb title
const breadcrumbTitle = computed(() => {
  if (isAllAlerts.value) return 'All Alerts'
  return displayAlert.value?.name ?? 'Alert'
})

function shouldSuppressBillingToast(error: unknown): boolean {
  return isApiError(error) && isBillingErrorCode(error.code)
}

function handleThreadBack() {
  closeThreadView()
}

function handleThreadRetry() {
  retryThreadFetch()
}

async function handleDeleteAlert() {
  if (isAllAlerts.value || !displayAlert.value) return
  if (confirm(`Are you sure you want to delete "${displayAlert.value.name}"?`)) {
    try {
      await alertsStore.remove(displayAlert.value.id)
      showSuccessToast('Alert Deleted', 'Successfully deleted alert')
      router.push('/home/alerts')
    } catch (e: unknown) {
      if (shouldSuppressBillingToast(e)) return
      showErrorToast('Failed to delete alert', e instanceof Error ? e.message : 'Unknown error')
    }
  }
}

// Clear history menu
const clearMenuOpen = ref(false)
const clearPeriods = [
  { label: 'Last 7 days', value: '7d' },
  { label: 'Last 30 days', value: '30d' },
  { label: 'Last 90 days', value: '90d' },
]

async function handleClearHistory(period: string) {
  clearMenuOpen.value = false
  if (!displayAlert.value) return
  try {
    await alertsStore.clearHistory(displayAlert.value.id, period)
    showSuccessToast('History Cleared', `Runs older than ${period} have been removed`)
  } catch (e: unknown) {
    if (shouldSuppressBillingToast(e)) return
    showErrorToast('Failed to clear history', e instanceof Error ? e.message : 'Unknown error')
  }
}

function handleClearMenuClickOutside(e: MouseEvent) {
  const target = e.target as HTMLElement
  if (!target.closest('.clear-history-menu')) {
    clearMenuOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClearMenuClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClearMenuClickOutside)
})

// Format timestamps
function formatTime(iso: string | null): string {
  if (!iso) return '—'
  return new Date(iso).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function formatDuration(ms: number | null): string {
  if (ms == null) return '—'
  if (ms < 1000) return `${ms}ms`
  return `${(ms / 1000).toFixed(1)}s`
}

function handleRunClick(run: AlertRun) {
  router.push(`/home/alerts/${run.alert_id}/runs/${run.id}`)
}

function alertFrequencyLabel(): string {
  if (!displayAlert.value) return ''
  return displayAlert.value.is_once_off ? 'once-off' : displayAlert.value.frequency
}

// Window resize handler
function handleResize() {
  windowWidth.value = window.innerWidth
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
})

// Fetch alert + runs whenever route ID changes
watch(
  () => route.params.id,
  (newId) => {
    if (isBillingGated.value) return
    if (newId === 'all') {
      void alertsStore.fetchAllRuns()
    } else if (newId) {
      void alertsStore.fetchAlert(newId as string)
    }
  },
  { immediate: true },
)

watch(
  () => isBillingGated.value,
  (billingGateRequired) => {
    if (billingGateRequired) return
    const currentId = route.params.id
    if (currentId === 'all') {
      void alertsStore.fetchAllRuns()
      return
    }
    if (currentId) {
      void alertsStore.fetchAlert(currentId as string)
    }
  },
)
</script>

<template>
  <!-- Canvas split wrapper -->
  <div
    class="transition-all duration-500 ease-out"
    :style="canvasOpen && windowWidth >= 1280 ? { marginRight: `${canvasWidth}vw` } : {}"
  >
    <AppLayout>
      <!-- Breadcrumbs -->
      <template #breadcrumbs>
        <div class="flex items-center gap-2 text-sm">
          <router-link to="/home/alerts" class="text-secondary hover:text-primary transition-colors">
            Smart Alerts
          </router-link>
          <ChevronRight :size="14" class="text-tertiary" />
          <span class="text-primary font-medium truncate max-w-[200px]">{{ breadcrumbTitle }}</span>
        </div>
      </template>

      <!-- Main Content -->
      <div class="mx-auto mt-6 max-w-6xl space-y-6 px-2 md:px-0">
        <FeatureAccessNotice
          v-if="isBillingGated"
          eyebrow="Alert history"
          title="Unlock alert run history."
          description="This view shows how an alert is performing over time. Reactivate billing to load run history, delivery outcomes, and management controls."
          intent="alerts"
          :highlights="[
            'Historical runs, failures, and delivery volume return immediately.',
            'Builder and Pro control how much alert activity you can keep live.',
            'Checkout returns you to the workspace once billing is active.',
          ]"
        />

        <template v-else>
        <!-- Loading skeleton -->
        <div v-if="alertsStore.detailLoading" class="space-y-6">
          <!-- Header: name + action buttons -->
          <div class="flex items-center justify-between">
            <div class="space-y-2">
              <div class="h-6 w-48 shimmer rounded" />
              <div class="h-4 w-56 shimmer rounded" />
            </div>
            <div class="flex gap-2">
              <div class="h-9 w-32 shimmer rounded-xl" />
              <div class="h-9 w-28 shimmer rounded-xl" />
            </div>
          </div>

          <!-- Keywords -->
          <div class="flex flex-wrap gap-2">
            <div class="h-7 w-20 shimmer rounded-2xl" />
            <div class="h-7 w-28 shimmer rounded-2xl" />
            <div class="h-7 w-16 shimmer rounded-2xl" />
          </div>

          <!-- Run rows -->
          <div class="space-y-0">
            <div class="py-4 border-b border-subtle">
              <div class="flex items-center justify-between gap-4">
                <div class="flex items-center gap-3">
                  <div class="w-5 h-5 rounded-full shimmer shrink-0" />
                  <div class="space-y-1.5">
                    <div class="h-4 w-48 shimmer rounded" />
                    <div class="h-3 w-28 shimmer rounded" />
                  </div>
                </div>
                <div class="h-5 w-12 shimmer rounded-md shrink-0" />
              </div>
            </div>
            <div class="py-4 border-b border-subtle">
              <div class="flex items-center justify-between gap-4">
                <div class="flex items-center gap-3">
                  <div class="w-5 h-5 rounded-full shimmer shrink-0" />
                  <div class="space-y-1.5">
                    <div class="h-4 w-40 shimmer rounded" />
                    <div class="h-3 w-32 shimmer rounded" />
                  </div>
                </div>
                <div class="h-5 w-12 shimmer rounded-md shrink-0" />
              </div>
            </div>
            <div class="py-4">
              <div class="flex items-center justify-between gap-4">
                <div class="flex items-center gap-3">
                  <div class="w-5 h-5 rounded-full shimmer shrink-0" />
                  <div class="space-y-1.5">
                    <div class="h-4 w-44 shimmer rounded" />
                    <div class="h-3 w-24 shimmer rounded" />
                  </div>
                </div>
                <div class="h-5 w-12 shimmer rounded-md shrink-0" />
              </div>
            </div>
          </div>
        </div>

        <!-- Error state -->
        <div
          v-else-if="alertsStore.error"
          class="flex flex-col items-center justify-center py-16 px-4 text-center"
        >
          <XCircle :size="40" class="text-error mb-4" />
          <h3 class="text-base font-medium text-primary mb-1">Failed to load alert</h3>
          <p class="text-sm text-secondary">{{ alertsStore.error }}</p>
        </div>

        <!-- All-alerts aggregate view -->
        <template v-else-if="isAllAlerts">
          <!-- Header -->
          <div>
            <h2 class="text-lg font-semibold text-primary">All Alerts</h2>
            <p class="text-sm text-secondary mt-0.5">
              {{ runs.length }} run{{ runs.length !== 1 ? 's' : '' }} across all alerts
            </p>
          </div>

          <!-- Runs list -->
          <div v-if="runs.length > 0" class="space-y-0">
            <div
              v-for="run in runs"
              :key="run.id"
              class="py-4 border-b border-subtle cursor-pointer hover:bg-strata-800/50 transition-colors"
              @click="handleRunClick(run)"
            >
              <div class="flex items-center justify-between gap-4">
                <div class="flex items-center gap-3 flex-1 min-w-0">
                  <div class="shrink-0">
                    <CheckCircle v-if="run.status === 'success'" :size="20" class="text-mint" />
                    <Clock
                      v-else-if="run.status === 'no_results'"
                      :size="20"
                      class="text-tertiary"
                    />
                    <XCircle v-else :size="20" class="text-error" />
                  </div>
                  <div class="min-w-0">
                    <span
                      class="inline-block text-xs font-medium text-secondary bg-strata-800 px-2 py-0.5 rounded-md mb-1"
                    >
                      {{ run.alert_name }}
                    </span>
                    <p class="text-sm font-medium text-primary">
                      <span v-if="run.status === 'success'">
                        {{ run.results_found }} result{{ run.results_found !== 1 ? 's' : '' }} found
                        <span class="text-tertiary font-normal mx-1.5">•</span>
                        {{ run.results_sent }} sent
                      </span>
                      <span
                        v-else-if="run.status === 'no_results'"
                        class="text-secondary font-normal"
                      >
                        No results found
                      </span>
                      <span v-else class="text-error font-normal">
                        {{ run.error_message || 'Execution failed' }}
                      </span>
                    </p>
                    <p class="text-xs text-tertiary mt-0.5">{{ formatTime(run.started_at) }}</p>
                  </div>
                </div>
                <span
                  v-if="run.execution_time_ms != null"
                  class="text-xs text-tertiary bg-strata-850 px-2 py-0.5 rounded-md shrink-0"
                >
                  {{ formatDuration(run.execution_time_ms) }}
                </span>
              </div>
            </div>
          </div>

          <!-- Empty state -->
          <div v-else class="flex flex-col items-center justify-center py-16 px-4 text-center">
            <div
              class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4"
            >
              <Clock :size="24" class="text-tertiary" />
            </div>
            <h3 class="text-base font-medium text-primary mb-1">No runs yet</h3>
            <p class="text-sm text-secondary max-w-sm">
              None of your alerts have executed yet. They will run automatically on their schedules.
            </p>
          </div>
        </template>

        <!-- Single alert loaded -->
        <template v-else-if="displayAlert">
          <!-- Header row: alert name + delete -->
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-lg font-semibold text-primary">{{ displayAlert.name }}</h2>
              <p class="text-sm text-secondary mt-0.5">
                <span class="capitalize">{{ alertFrequencyLabel() }}</span>
                <span class="text-tertiary mx-2">•</span>
                <span class="capitalize">{{ displayAlert.mode }}</span>
                <span class="text-tertiary mx-2">•</span>
                <span class="inline-flex items-center">
                  <StackedSourceIcons :sources="displayAlert.sources" size="sm" />
                </span>
              </p>
            </div>
            <div v-if="!isAllAlerts" class="flex items-center gap-2">
              <!-- Clear history dropdown -->
              <div class="relative clear-history-menu">
                <button
                  @click.stop="clearMenuOpen = !clearMenuOpen"
                  class="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-strata-800 bg-strata-850/70 text-xs font-medium text-secondary transition-all hover:bg-strata-800 hover:text-primary"
                >
                  <Eraser :size="16" />
                  <span>Clear history</span>
                </button>
                <div
                  v-if="clearMenuOpen"
                  class="absolute right-0 top-full mt-1.5 w-44 bg-elevated border border-strata-700 rounded-lg shadow-2xl overflow-hidden z-[50] p-1"
                >
                  <button
                    v-for="p in clearPeriods"
                    :key="p.value"
                    @click="handleClearHistory(p.value)"
                    class="w-full text-left px-3 py-2 rounded-md text-xs text-secondary hover:text-primary hover:bg-strata-700 transition-colors"
                  >
                    {{ p.label }}
                  </button>
                </div>
              </div>

              <!-- Delete alert -->
              <button
                @click="handleDeleteAlert"
                class="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-strata-800 bg-strata-850/70 text-xs font-medium text-secondary transition-all hover:bg-strata-800 hover:text-primary"
              >
                <Trash2 :size="16" />
                <span>Delete</span>
              </button>
            </div>
          </div>

          <!-- Keywords / query pill row -->
          <div class="flex flex-wrap gap-2">
            <span
              v-for="(kw, idx) in keywords"
              :key="idx"
              class="inline-flex items-center px-2.5 py-1 bg-strata-800 border border-strata-700 text-primary text-xs font-medium rounded-2xl"
            >
              {{ kw }}
            </span>
            <span v-if="displayAlert.mode !== 'keyword'" class="text-sm text-secondary italic"
              >"{{ displayAlert.query }}"</span
            >
          </div>

          <!-- Runs list -->
          <div v-if="runs.length > 0" class="space-y-0">
            <div
              v-for="run in runs"
              :key="run.id"
              class="py-4 border-b border-subtle cursor-pointer hover:bg-strata-800/50 transition-colors"
              @click="handleRunClick(run)"
            >
              <div class="flex items-center justify-between gap-4">
                <!-- Status icon + summary -->
                <div class="flex items-center gap-3 flex-1 min-w-0">
                  <div class="shrink-0">
                    <CheckCircle v-if="run.status === 'success'" :size="20" class="text-mint" />
                    <Clock
                      v-else-if="run.status === 'no_results'"
                      :size="20"
                      class="text-tertiary"
                    />
                    <XCircle v-else :size="20" class="text-error" />
                  </div>
                  <div class="min-w-0">
                    <p class="text-sm font-medium text-primary">
                      <span v-if="run.status === 'success'">
                        {{ run.results_found }} result{{ run.results_found !== 1 ? 's' : '' }} found
                        <span class="text-tertiary font-normal mx-1.5">•</span>
                        {{ run.results_sent }} sent
                      </span>
                      <span
                        v-else-if="run.status === 'no_results'"
                        class="text-secondary font-normal"
                      >
                        No results found
                      </span>
                      <span v-else class="text-error font-normal">
                        {{ run.error_message || 'Execution failed' }}
                      </span>
                    </p>
                    <p class="text-xs text-tertiary mt-0.5">{{ formatTime(run.started_at) }}</p>
                  </div>
                </div>

                <!-- Execution time badge -->
                <span
                  v-if="run.execution_time_ms != null"
                  class="text-xs text-tertiary bg-strata-850 px-2 py-0.5 rounded-md shrink-0"
                >
                  {{ formatDuration(run.execution_time_ms) }}
                </span>
              </div>
            </div>
          </div>

          <!-- Empty runs state -->
          <div v-else class="flex flex-col items-center justify-center py-16 px-4 text-center">
            <div
              class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4"
            >
              <Clock :size="24" class="text-tertiary" />
            </div>
            <h3 class="text-base font-medium text-primary mb-1">No runs yet</h3>
            <p class="text-sm text-secondary max-w-sm">
              {{
                displayAlert.is_once_off
                  ? "This once-off alert hasn't executed yet."
                  : "This alert hasn't executed yet. It will run automatically on its schedule."
              }}
            </p>
          </div>
        </template>

        <!-- No alert (e.g. "all" view without data) -->
        <div v-else class="flex flex-col items-center justify-center py-16 px-4 text-center">
          <div
            class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4"
          >
            <PanelRight :size="24" class="text-tertiary" />
          </div>
          <h3 class="text-base font-medium text-primary mb-1">Alert not found</h3>
          <p class="text-sm text-secondary max-w-sm">
            This alert doesn't exist or has been deleted.
          </p>
        </div>
        </template>
      </div>
    </AppLayout>

    <!-- Canvas Panel -->
    <SearchCanvasPanel
      v-if="!isBillingGated"
      v-model:activeTab="activeTab"
      :open="canvasOpen"
      :window-width="windowWidth"
      :canvas-width="canvasWidth"
      :tabs="canvasTabs"
      :search-sources="displayAlert?.sources ?? []"
      :search-subreddits="displayAlert?.filters?.subreddits ?? []"
      :search-keywords="keywords"
      :thread-detail="threadDetail"
      :is-thread-view-active="isThreadViewActive"
      :is-thread-loading="isThreadLoading"
      :thread-error="threadError"
      @close="canvasOpen = false"
      @thread-back="handleThreadBack"
      @thread-retry="handleThreadRetry"
    />
  </div>
</template>
