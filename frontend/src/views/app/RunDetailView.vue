<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, provide, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  PanelRight,
  ChevronRight,
  CheckCircle,
  Clock,
  XCircle,
  ChevronDown,
  Check,
} from 'lucide-vue-next'
import AppLayout from '@/layouts/AppLayout.vue'
import FeatureAccessNotice from '@/components/billing/FeatureAccessNotice.vue'
import SearchResultsSection from '@/components/search/SearchResultsSection.vue'
import SearchCanvasPanel from '@/components/search/SearchCanvasPanel.vue'
import StackedSourceIcons from '@/components/ui/StackedSourceIcons.vue'
import DeliveryChannelIcons from '@/components/ui/DeliveryChannelIcons.vue'
import FilterIndicator from '@/components/search/FilterIndicator.vue'
import { useToast } from '@/composables/useToast'
import { useThreadDetail } from '@/composables/useThreadDetail'
import { useRunDetail } from '@/composables/useRunDetail'
import { useAuthStore } from '@/stores/auth'
import { useCanvasFilters } from '@/stores/canvasFilters'
import { sortResults, SORT_OPTIONS } from '@/utils/sortResults'
import {
  DESKTOP_CANVAS_SPLIT_BREAKPOINT,
  getCanvasPanelWidthVw,
} from '@/utils/canvasLayout'
import type { NormalizedResult } from '@/types/search'
import type { ThreadSource } from '@/types/thread'
import { trackResultOpen } from '@/services/engagement'
import { normalizeSubredditKey } from '@/services/subreddits'

/**
 * Run Detail View
 * Shows results for a specific alert run with thread detail canvas.
 * Isolated state from SearchView and AlertDetailView.
 */

const route = useRoute()
const router = useRouter()
const { success: showSuccessToast } = useToast()
const authStore = useAuthStore()
const isBillingGated = computed(() => authStore.billingGateRequired)

// Destructure composable — top-level refs/computeds are auto-unwrapped in templates
const {
  displayResults,
  filteredResults,
  activeFilters,
  displayAlert,
  displayRun,
  currentSort,
  canvasState,
  canvasOpen,
  canvasWidth,
  activeCanvasTab,
  canvasTabs,
  keywords,
  breadcrumbTitle,
  loading,
  error: runError,
  fetchRunDetail,
  toggleCanvas,
} = useRunDetail()

// Route params
const alertId = computed(() => route.params.alertId as string)
const runId = computed(() => route.params.runId as string)

// Thread detail composable (separate instance, not shared with SearchView)
const {
  threadDetail,
  isLoading: isThreadLoading,
  error: threadError,
  activeResultId,
  isThreadViewActive,
  selectResult,
  closeThreadView,
  retry: retryThreadFetch,
} = useThreadDetail()

// Canvas filter store (for clear-filter handlers)
const canvasFilterStore = useCanvasFilters()

// Window size
const windowWidth = ref(window.innerWidth)
const canvasSplitWidth = computed(() => canvasWidth.value)
const canvasPanelWidth = computed(() =>
  getCanvasPanelWidthVw(canvasSplitWidth.value, windowWidth.value),
)
const isDesktopCanvasSplit = computed(
  () => canvasOpen.value && windowWidth.value >= DESKTOP_CANVAS_SPLIT_BREAKPOINT,
)

// Provide run detail state for canvas panel
provide('searchResults', displayResults)
provide(
  'totalResults',
  computed(() => displayResults.value.length),
)
provide(
  'searchQuery',
  computed(() => displayAlert.value?.query ?? ''),
)
// Canvas tabs inject these — provide filtered (for Sources) and unfiltered (for Trends timeline)
provide('filteredResults', filteredResults)
provide('trendResults', displayResults)
provide('threadDetail', threadDetail)
provide('isThreadViewActive', isThreadViewActive)
provide('isThreadLoading', isThreadLoading)
provide('threadError', threadError)

// Sorted results — reads from filteredResults so canvas interactions filter the list
const sortedResults = computed(() => {
  return sortResults(filteredResults.value, currentSort.value)
})

// Keyword highlighting: canvas keyword selections take priority over alert keywords
const highlightKeywords = computed(() => {
  if (canvasFilterStore.keywordWords.length > 0) {
    return canvasFilterStore.keywordWords
  }
  return keywords.value
})

// Delivery channels derived from alert flags
const channels = computed(() => {
  if (!displayAlert.value) return []
  const ch: string[] = []
  if (displayAlert.value.email_enabled) ch.push('email')
  return ch
})

const frequencyLabel = computed(() => {
  if (!displayAlert.value) return ''
  return displayAlert.value.is_once_off ? 'once-off' : displayAlert.value.frequency
})

// Sort dropdown state
const sortDropdownOpen = ref(false)
const sortPopupPos = ref({ top: 0, left: 0 })
const sortButtonRef = ref<HTMLElement | null>(null)

function toggleSortDropdown() {
  if (!sortButtonRef.value) return
  if (!sortDropdownOpen.value) {
    const rect = sortButtonRef.value.getBoundingClientRect()
    sortPopupPos.value = { top: rect.bottom + 10, left: rect.left }
  }
  sortDropdownOpen.value = !sortDropdownOpen.value
}

function selectSortOption(option: string) {
  currentSort.value = option
  sortDropdownOpen.value = false
}

function handleClickOutside(event: MouseEvent) {
  if (!(event.target as HTMLElement).closest('.dropdown-sort')) {
    sortDropdownOpen.value = false
  }
}

function handleSaveResult(resultId: string) {
  console.log('Save result:', resultId)
  showSuccessToast('Saved to Library', 'Result saved successfully')
}

function handleClearFilter(type: string, label: string) {
  if (type === 'dateRange') {
    canvasFilterStore.setDateRange(null)
  } else if (type === 'sentiment') {
    canvasFilterStore.toggleSentiment(label.toLowerCase() as 'positive' | 'neutral' | 'negative')
  } else if (type === 'source') {
    canvasFilterStore.toggleSource(label.toLowerCase().replace(' ', ''))
  } else if (type === 'subreddit') {
    canvasFilterStore.toggleSubreddit(normalizeSubredditKey(label))
  } else if (type === 'appstoreRating') {
    canvasFilterStore.toggleAppStoreRating(parseInt(label.match(/(\d+)/)?.[1] || '0'))
  } else if (type === 'googleplayRating') {
    canvasFilterStore.toggleGooglePlayRating(parseInt(label.match(/(\d+)/)?.[1] || '0'))
  } else if (type === 'engagement') {
    canvasFilterStore.setCommentRange(null)
  } else if (type === 'keyword') {
    const idx = canvasFilterStore.keywordWords.indexOf(label)
    if (idx > -1) {
      canvasFilterStore.keywordWords.splice(idx, 1)
    }
  }
}

function handleClearAllFilters() {
  canvasFilterStore.resetAll()
}

async function handleResultClick(result: NormalizedResult) {
  trackResultOpen(result, {
    alert_id: alertId.value,
    run_id: runId.value,
  })

  const threadSources: ThreadSource[] = ['reddit', 'hackernews', 'producthunt']
  if (!threadSources.includes(result.source)) {
    return
  }

  if (!canvasOpen.value) {
    canvasState.value.open = true
  }

  const itemId = result.source_id || result.id
  await selectResult(itemId, result.source as ThreadSource)
}

function handleThreadBack() {
  closeThreadView()
}

function handleThreadRetry() {
  retryThreadFetch()
}

function handleResize() {
  windowWidth.value = window.innerWidth
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
  document.addEventListener('click', handleClickOutside)
  if (!isBillingGated.value) {
    void fetchRunDetail(alertId.value, runId.value)
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  document.removeEventListener('click', handleClickOutside)
})

watch([() => route.params.alertId, () => route.params.runId], ([newAlertId, newRunId]) => {
  if (isBillingGated.value) return
  if (newAlertId && newRunId) {
    void fetchRunDetail(newAlertId as string, newRunId as string)
  }
})

watch(
  () => isBillingGated.value,
  (billingGateRequired) => {
    if (!billingGateRequired && alertId.value && runId.value) {
      void fetchRunDetail(alertId.value, runId.value)
    }
  },
)

watch(
  () => route.query.canvas,
  (canvasQuery) => {
    const shouldBeOpen = canvasQuery === '1'
    if (canvasState.value.open !== shouldBeOpen) {
      canvasState.value.open = shouldBeOpen
    }
  },
  { immediate: true },
)

watch(canvasOpen, (isOpen) => {
  const currentState = route.query.canvas === '1'
  if (currentState === isOpen) return

  const nextQuery = { ...route.query }
  if (isOpen) {
    nextQuery.canvas = '1'
  } else {
    delete nextQuery.canvas
  }

  router.replace({ query: nextQuery })
})
</script>

<template>
  <!-- Canvas split wrapper -->
  <div
    class="transition-all duration-500 ease-out"
    :style="isDesktopCanvasSplit ? { marginRight: `${canvasSplitWidth}vw` } : {}"
  >
    <AppLayout :align-content-right="isDesktopCanvasSplit">
      <!-- Breadcrumbs with Canvas Toggle -->
      <template #breadcrumbs>
        <div class="flex items-center justify-between gap-3 flex-1">
          <div class="flex items-center gap-2 text-sm">
            <router-link
              to="/home/alerts"
              class="text-secondary hover:text-primary transition-colors"
            >
              Smart Alerts
            </router-link>
            <ChevronRight :size="14" class="text-tertiary" />
            <router-link
              :to="`/home/alerts/${alertId}`"
              class="text-secondary hover:text-primary transition-colors truncate max-w-[150px]"
            >
              {{ displayAlert?.name ?? 'Alert' }}
            </router-link>
            <ChevronRight :size="14" class="text-tertiary" />
            <span class="text-primary font-medium truncate max-w-[200px]">{{
              breadcrumbTitle
            }}</span>
          </div>

          <!-- Canvas Toggle -->
          <button
            @click="toggleCanvas"
            class="w-9 h-9 rounded-full flex items-center justify-center transition-all"
            :class="[
              canvasOpen
                ? 'bg-strata-800 text-mint'
                : 'bg-strata-800 hover:bg-strata-700 text-secondary hover:text-primary',
            ]"
            aria-label="Toggle canvas"
          >
            <PanelRight :size="18" />
          </button>
        </div>
      </template>

      <!-- Page Header (hidden) -->
      <template #page-header>
        <div></div>
      </template>

      <FeatureAccessNotice
        v-if="isBillingGated"
        eyebrow="Run detail"
        title="Unlock result-level run analysis."
        description="Open the run workspace now, then activate billing to inspect real results, source mix, and thread-level drill-downs."
        intent="alerts"
        :highlights="[
          'Inspect run outcomes, result quality, and delivery channels in one place.',
          'Canvas filters and result sorting stay ready when billing resumes.',
          'Upgrading returns you to the exact run you were trying to open.',
        ]"
      />

      <template v-else>
      <!-- Loading state -->
      <div
        v-if="loading"
        class="mx-auto mt-6 flex min-h-full max-w-6xl flex-col space-y-6 px-2 md:px-0"
      >
        <!-- Header + stats + keywords -->
        <div class="space-y-3">
          <div class="flex items-center gap-3">
            <div class="w-5 h-5 rounded-full shimmer shrink-0" />
            <div class="h-5 w-44 shimmer rounded" />
            <div class="h-4 w-20 shimmer rounded" />
          </div>
          <!-- Stats row: Found / Sent / Sources -->
          <div class="flex items-center gap-8 py-2.5">
            <div class="space-y-1.5">
              <div class="h-3 w-12 shimmer rounded" />
              <div class="h-4 w-8 shimmer rounded" />
            </div>
            <div class="space-y-1.5">
              <div class="h-3 w-8 shimmer rounded" />
              <div class="h-4 w-12 shimmer rounded" />
            </div>
            <div class="space-y-1.5">
              <div class="h-3 w-16 shimmer rounded" />
              <div class="h-5 w-20 shimmer rounded" />
            </div>
          </div>
          <!-- Keywords -->
          <div class="flex flex-wrap gap-1.5">
            <div class="h-7 w-20 shimmer rounded-2xl" />
            <div class="h-7 w-24 shimmer rounded-2xl" />
            <div class="h-7 w-16 shimmer rounded-2xl" />
          </div>
        </div>

        <!-- Sort bar -->
        <div class="flex items-center justify-between border-t border-subtle pt-3">
          <div class="h-4 w-28 shimmer rounded" />
          <div class="h-3 w-16 shimmer rounded" />
        </div>

        <!-- Result cards -->
        <div class="space-y-4">
          <div class="border-b border-subtle pb-4 space-y-2.5">
            <div class="flex items-center gap-2">
              <div class="h-4 w-16 shimmer rounded-full" />
              <div class="h-3 w-12 shimmer rounded" />
            </div>
            <div class="h-4 w-3/4 shimmer rounded" />
            <div class="h-3 w-full shimmer rounded" />
            <div class="h-3 w-5/6 shimmer rounded" />
          </div>
          <div class="border-b border-subtle pb-4 space-y-2.5">
            <div class="flex items-center gap-2">
              <div class="h-4 w-20 shimmer rounded-full" />
              <div class="h-3 w-14 shimmer rounded" />
            </div>
            <div class="h-4 w-2/3 shimmer rounded" />
            <div class="h-3 w-full shimmer rounded" />
            <div class="h-3 w-4/5 shimmer rounded" />
          </div>
          <div class="pb-4 space-y-2.5">
            <div class="flex items-center gap-2">
              <div class="h-4 w-16 shimmer rounded-full" />
              <div class="h-3 w-10 shimmer rounded" />
            </div>
            <div class="h-4 w-4/5 shimmer rounded" />
            <div class="h-3 w-full shimmer rounded" />
            <div class="h-3 w-3/4 shimmer rounded" />
          </div>
        </div>
      </div>

      <!-- Error state -->
      <div
        v-else-if="runError"
        class="mx-auto flex min-h-full max-w-6xl flex-col px-2 md:px-0"
      >
        <div class="flex flex-col items-center justify-center py-16 px-4 text-center flex-1">
          <div
            class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4"
          >
            <XCircle :size="28" class="text-error" />
          </div>
          <h3 class="text-base font-medium text-primary mb-1">Failed to load run</h3>
          <p class="text-sm text-secondary">{{ runError }}</p>
        </div>
      </div>

      <!-- Run content -->
      <div
        v-else-if="displayRun && displayAlert"
        class="mx-auto mt-6 flex min-h-full max-w-6xl flex-col px-2 md:px-0"
      >
        <!-- Header block -->
        <div class="mb-5">
          <!-- Alert name + status icon -->
          <div class="flex items-center gap-3 mb-3">
            <CheckCircle
              v-if="displayRun.status === 'success'"
              :size="20"
              class="text-mint shrink-0"
            />
            <Clock
              v-else-if="displayRun.status === 'no_results'"
              :size="20"
              class="text-tertiary shrink-0"
            />
            <XCircle v-else :size="20" class="text-error shrink-0" />

            <div class="min-w-0">
              <h2 class="text-base font-semibold text-primary">{{ displayAlert.name }}</h2>
            </div>
            <span class="text-tertiary mx-1.5">•</span>
            <p class="text-xs text-secondary mt-0.5">
              <span class="capitalize">{{ frequencyLabel }}</span>
              <span class="text-tertiary mx-1.5">•</span>
              <!-- <span>{{ breadcrumbTitle }}</span>
              <span v-if="displayRun.execution_time_ms" class="text-tertiary mx-1.5">•</span> -->
              <span v-if="displayRun.execution_time_ms">
                {{ (displayRun.execution_time_ms / 1000).toFixed(1) }}s
              </span>
            </p>
          </div>

          <!-- Summary row: Found | Sent | Sources -->
          <div class="flex items-center gap-5 py-2.5">
            <!-- Found -->
            <div class="flex flex-col gap-0.5">
              <p class="text-xs uppercase tracking-wide">Found</p>
              <p class="text-sm font-semibold text-primary">{{ displayRun.results_found }}</p>
            </div>

            <!-- Sent + channel icons -->
            <div class="flex flex-col gap-0.5">
              <p class="text-xs uppercase tracking-wide">Sent</p>
              <div class="flex items-center gap-2">
                <p class="text-sm font-semibold text-primary">{{ displayRun.results_sent }}</p>
                <DeliveryChannelIcons :channels="channels" size="sm" />
              </div>
            </div>

            <!-- Sources with stacked icons -->
            <div class="flex flex-col gap-0.5">
              <p class="text-xs uppercase tracking-wide">Sources</p>
              <StackedSourceIcons :sources="displayAlert.sources" size="sm" />
            </div>
          </div>

          <!-- Keywords pills -->
          <div v-if="keywords.length > 0" class="flex flex-wrap gap-1.5 mt-2">
            <span
              v-for="(kw, idx) in keywords"
              :key="idx"
              class="inline-flex items-center px-2.5 py-1 bg-strata-800 border border-strata-700 text-primary text-xs font-medium rounded-2xl"
            >
              {{ kw }}
            </span>
          </div>
        </div>

        <!-- Divider + sort row (sticky below breadcrumbs) -->
        <div
          class="flex items-center justify-between border-t border-subtle pt-3 pb-4 sticky top-16 z-[9] bg-base"
        >
          <div class="relative dropdown-sort">
            <button
              ref="sortButtonRef"
              @click.stop="toggleSortDropdown"
              class="flex items-center gap-1.5 text-secondary hover:text-primary transition-colors"
            >
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="14"
                height="14"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              >
                <path d="m3 16 4 4 4-4" />
                <path d="M7 20V4" />
                <path d="m21 8-4-4-4 4" />
                <path d="M17 4v16" />
              </svg>
              <span class="text-sm font-medium">{{ currentSort }}</span>
              <ChevronDown :size="12" />
            </button>

            <!-- Sort popup -->
            <Teleport to="body">
              <div
                v-if="sortDropdownOpen"
                class="dropdown-sort fixed w-52 bg-elevated rounded-2xl shadow-2xl overflow-hidden z-100"
                :style="{ top: `${sortPopupPos.top}px`, left: `${sortPopupPos.left}px` }"
              >
                <div class="p-2 space-y-0.5">
                  <button
                    v-for="option in SORT_OPTIONS"
                    :key="option"
                    @click.stop="selectSortOption(option)"
                    class="w-full flex items-center gap-3 px-3 py-2 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary text-secondary"
                  >
                    <span class="text-sm flex-1 font-medium">{{ option }}</span>
                    <Check v-if="currentSort === option" :size="14" class="text-mint shrink-0" />
                  </button>
                </div>
              </div>
            </Teleport>
          </div>

          <span class="text-xs text-tertiary"
            >{{ sortedResults.length }} result{{ sortedResults.length !== 1 ? 's' : '' }}</span
          >
        </div>

        <!-- Active filter indicator bar -->
        <FilterIndicator
          v-if="activeFilters.length > 0"
          :active-filters="activeFilters"
          :total-results="displayResults.length"
          :filtered-results="sortedResults.length"
          @clear-filter="handleClearFilter"
          @clear-all="handleClearAllFilters"
        />

        <!-- Results Section -->
        <div v-if="sortedResults.length > 0" class="flex-1">
          <SearchResultsSection
            :results="sortedResults"
            :has-searched="true"
            :keywords="highlightKeywords"
            :active-result-id="activeResultId"
            @save="handleSaveResult"
            @result-click="handleResultClick"
          />
        </div>

        <!-- Empty State (no results) -->
        <div v-else class="flex-1 flex flex-col items-center justify-center py-16 px-4 text-center">
          <div
            class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4"
          >
            <Clock :size="24" class="text-tertiary" />
          </div>
          <h3 class="text-base font-medium text-primary mb-1">No results in this run</h3>
          <p class="text-sm text-secondary max-w-sm">
            {{
              displayRun.status === 'no_results'
                ? 'No results matched the alert criteria.'
                : 'Results data not available.'
            }}
          </p>
        </div>
      </div>

      <!-- Run not found -->
      <div v-else class="mx-auto flex min-h-full max-w-6xl flex-col px-2 md:px-0">
        <div class="flex flex-col items-center justify-center py-16 px-4 text-center flex-1">
          <div
            class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4"
          >
            <XCircle :size="24" class="text-tertiary" />
          </div>
          <h3 class="text-base font-medium text-primary mb-1">Run not found</h3>
          <p class="text-sm text-secondary">This run doesn't exist.</p>
        </div>
      </div>
      </template>
    </AppLayout>

    <!-- Canvas Panel -->
    <SearchCanvasPanel
      v-if="!isBillingGated"
      v-model:activeTab="activeCanvasTab"
      :open="canvasOpen"
      :window-width="windowWidth"
      :canvas-width="canvasPanelWidth"
      :split-start-vw="canvasSplitWidth"
      :tabs="canvasTabs"
      :search-sources="displayAlert?.sources ?? []"
      :search-subreddits="displayAlert?.filters?.subreddits ?? []"
      :search-keywords="keywords"
      :thread-detail="threadDetail"
      :is-thread-view-active="isThreadViewActive"
      :is-thread-loading="isThreadLoading"
      :thread-error="threadError"
      @close="canvasState.open = false"
      @thread-back="handleThreadBack"
      @thread-retry="handleThreadRetry"
    />
  </div>
</template>
