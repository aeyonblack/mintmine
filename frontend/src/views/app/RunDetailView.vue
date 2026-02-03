<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, provide, watch } from 'vue'
import { useRoute } from 'vue-router'
import { PanelRight, ChevronRight } from 'lucide-vue-next'
import AppLayout from '@/layouts/AppLayout.vue'
import SearchActionBar from '@/components/search/SearchActionBar.vue'
import SearchResultsSection from '@/components/search/SearchResultsSection.vue'
import SearchCanvasPanel from '@/components/search/SearchCanvasPanel.vue'
import { useToast } from '@/composables/useToast'
import { useThreadDetail } from '@/composables/useThreadDetail'
import { useRunDetail } from '@/composables/useRunDetail'
import { sortResults, SORT_OPTIONS } from '@/utils/sortResults'
import type { ThreadSource } from '@/types/thread'

/**
 * Run Detail View
 * Shows results for a specific alert run with thread detail canvas.
 * Isolated state from SearchView and AlertDetailView.
 * Mirrors SearchView split-screen layout and behavior.
 */

const route = useRoute()
const { success: showSuccessToast } = useToast()

// Destructure composable — top-level refs/computeds are auto-unwrapped in templates
const {
  displayResults,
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

// Window size
const windowWidth = ref(window.innerWidth)

// Provide run detail state for canvas panel
provide('searchResults', displayResults)
provide('totalResults', computed(() => displayResults.value.length))
provide('searchQuery', computed(() => displayAlert.value?.query ?? ''))
provide('threadDetail', threadDetail)
provide('isThreadViewActive', isThreadViewActive)
provide('isThreadLoading', isThreadLoading)
provide('threadError', threadError)

// Sorted results
const sortedResults = computed(() => {
  return sortResults(displayResults.value, currentSort.value)
})

function handleSaveResult(resultId: string) {
  console.log('Save result:', resultId)
  showSuccessToast('Saved to Library', 'Result saved successfully')
}

async function handleResultClick(result: any) {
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
  fetchRunDetail(alertId.value, runId.value)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
})

watch(
  [() => route.params.alertId, () => route.params.runId],
  ([newAlertId, newRunId]) => {
    if (newAlertId && newRunId) {
      fetchRunDetail(newAlertId as string, newRunId as string)
    }
  },
)
</script>

<template>
  <!-- Canvas split wrapper - matches SearchView -->
  <div
    class="transition-all duration-500 ease-out"
    :style="canvasOpen && windowWidth >= 1280 ? { marginRight: `${canvasWidth}vw` } : {}"
  >
    <AppLayout>
      <!-- Breadcrumbs with Canvas Toggle -->
      <template #breadcrumbs>
        <div class="flex items-center justify-between gap-3 flex-1">
          <!-- Breadcrumb Navigation -->
          <div class="flex items-center gap-2 text-sm">
            <router-link
              to="/app/alerts"
              class="text-secondary hover:text-primary transition-colors"
            >
              Smart Alerts
            </router-link>
            <ChevronRight :size="14" class="text-tertiary" />
            <router-link
              :to="`/app/alerts/${alertId}`"
              class="text-secondary hover:text-primary transition-colors truncate max-w-[150px]"
            >
              {{ displayAlert?.name ?? 'Alert' }}
            </router-link>
            <ChevronRight :size="14" class="text-tertiary" />
            <span class="text-primary font-medium truncate max-w-[200px]">{{
              breadcrumbTitle
            }}</span>
          </div>

          <!-- Canvas Toggle Button -->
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

      <!-- Loading state -->
      <div v-if="loading" class="flex flex-col min-h-full max-w-5xl mx-auto px-2 md:px-0 space-y-6">
        <div class="h-10 bg-strata-850 rounded-xl animate-pulse" />
        <div class="h-32 bg-strata-850 rounded-xl animate-pulse" />
        <div class="h-40 bg-strata-850 rounded-xl animate-pulse" />
      </div>

      <!-- Error state -->
      <div v-else-if="runError" class="flex flex-col min-h-full max-w-5xl mx-auto px-2 md:px-0">
        <div class="flex flex-col items-center justify-center py-16 px-4 text-center flex-1">
          <div class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4">
            <span class="text-2xl">❌</span>
          </div>
          <h3 class="text-base font-medium text-primary mb-1">Failed to load run</h3>
          <p class="text-sm text-secondary">{{ runError }}</p>
        </div>
      </div>

      <!-- Run content -->
      <div v-else-if="displayRun && displayAlert" class="flex flex-col min-h-full max-w-5xl mx-auto px-2 md:px-0">
        <!-- Run Header Section -->
        <div class="space-y-4 mb-6">
          <!-- Alert name + Status Badge -->
          <div class="flex items-start justify-between gap-4">
            <div>
              <h2 class="text-lg font-semibold text-primary">{{ displayAlert.name }}</h2>
              <p class="text-sm text-secondary mt-0.5">
                <span>{{ displayAlert.frequency }}</span>
                <span class="text-tertiary mx-2">•</span>
                <span>{{ breadcrumbTitle }}</span>
                <span v-if="displayRun.execution_time_ms" class="text-tertiary mx-2">•</span>
                <span v-if="displayRun.execution_time_ms" class="text-xs text-tertiary">
                  {{ (displayRun.execution_time_ms / 1000).toFixed(1) }}s
                </span>
              </p>
            </div>
            <div
              class="px-3 py-1.5 rounded-lg text-sm font-medium shrink-0"
              :class="{
                'bg-mint/10 text-mint': displayRun.status === 'success',
                'bg-yellow-500/10 text-yellow-500': displayRun.status === 'no_results',
                'bg-error/10 text-error': displayRun.status === 'error',
              }"
            >
              {{ displayRun.status === 'success' ? '✓ Success' : displayRun.status === 'no_results' ? '— No results' : '✕ Error' }}
            </div>
          </div>

          <!-- Run metadata cards -->
          <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div class="px-4 py-3 bg-strata-850 rounded-xl border border-strata-800">
              <p class="text-xs text-tertiary font-medium uppercase tracking-wide mb-1">Found</p>
              <p class="text-lg font-semibold text-primary">{{ displayRun.results_found }}</p>
            </div>
            <div class="px-4 py-3 bg-strata-850 rounded-xl border border-strata-800">
              <p class="text-xs text-tertiary font-medium uppercase tracking-wide mb-1">Sent</p>
              <p class="text-lg font-semibold text-primary">{{ displayRun.results_sent }}</p>
            </div>
            <div class="px-4 py-3 bg-strata-850 rounded-xl border border-strata-800">
              <p class="text-xs text-tertiary font-medium uppercase tracking-wide mb-1">Sources</p>
              <p class="text-sm font-semibold text-primary">{{ displayAlert.sources.join(', ') }}</p>
            </div>
            <div class="px-4 py-3 bg-strata-850 rounded-xl border border-strata-800">
              <p class="text-xs text-tertiary font-medium uppercase tracking-wide mb-1">Mode</p>
              <p class="text-sm font-semibold text-primary capitalize">{{ displayAlert.mode }}</p>
            </div>
          </div>

          <!-- Keywords pills -->
          <div v-if="keywords.length > 0" class="flex flex-wrap gap-2">
            <span
              v-for="(kw, idx) in keywords"
              :key="idx"
              class="inline-flex items-center px-2.5 py-1 bg-strata-800 border border-strata-700 text-primary text-xs font-medium rounded-2xl"
            >
              {{ kw }}
            </span>
          </div>
        </div>

        <!-- Search Action Bar -->
        <SearchActionBar
          v-model:currentSort="currentSort"
          :has-results="sortedResults.length > 0"
          :sort-options="SORT_OPTIONS"
          :canvas-open="canvasOpen"
          :hide-canvas-toggle="false"
          @toggle-canvas="toggleCanvas"
        />

        <!-- Results Section -->
        <div v-if="sortedResults.length > 0" class="flex-1">
          <SearchResultsSection
            :results="sortedResults"
            :has-searched="true"
            :keywords="keywords"
            :active-result-id="activeResultId"
            @save="handleSaveResult"
            @result-click="handleResultClick"
          />
        </div>

        <!-- Empty State (no results) -->
        <div v-else class="flex-1 flex flex-col items-center justify-center py-16 px-4 text-center">
          <div class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4">
            <span class="text-2xl">📭</span>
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
      <div v-else class="flex flex-col min-h-full max-w-5xl mx-auto px-2 md:px-0">
        <div class="flex flex-col items-center justify-center py-16 px-4 text-center flex-1">
          <div class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4">
            <span class="text-2xl">🔍</span>
          </div>
          <h3 class="text-base font-medium text-primary mb-1">Run not found</h3>
          <p class="text-sm text-secondary">This run doesn't exist.</p>
        </div>
      </div>
    </AppLayout>

    <!-- Canvas Panel - matches SearchView -->
    <SearchCanvasPanel
      v-model:activeTab="activeCanvasTab"
      :open="canvasOpen"
      :window-width="windowWidth"
      :canvas-width="canvasWidth"
      :tabs="canvasTabs"
      :search-sources="displayAlert?.sources ?? []"
      :search-keywords="keywords"
      :thread-detail="threadDetail"
      :is-thread-view-active="isThreadViewActive"
      :is-thread-loading="isThreadLoading"
      :thread-error="threadError"
      @close="canvasState.value.open = false"
      @thread-back="handleThreadBack"
      @thread-retry="handleThreadRetry"
    />
  </div>
</template>
