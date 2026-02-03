<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, provide, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { PanelRight, Trash2, ChevronRight, ChevronLeft } from 'lucide-vue-next'
import AppLayout from '@/layouts/AppLayout.vue'
import SearchActionBar from '@/components/search/SearchActionBar.vue'
import SearchResultItem from '@/components/search/SearchResultItem.vue'
import SearchCanvasPanel from '@/components/search/SearchCanvasPanel.vue'
import { useToast } from '@/composables/useToast'
import { useThreadDetail } from '@/composables/useThreadDetail'
import { useRunDetail } from '@/composables/useRunDetail'
import { sortResults } from '@/utils/sortResults'
import type { ThreadSource } from '@/types/thread'

/**
 * Run Detail View
 * Shows results for a specific alert run with thread detail canvas.
 * Isolated state from SearchView and AlertDetailView.
 */

const route = useRoute()
const router = useRouter()
const { success: showSuccessToast } = useToast()
const runDetail = useRunDetail()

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
provide('searchResults', runDetail.displayResults)
provide(
  'totalResults',
  computed(() => runDetail.displayResults.length),
)
provide(
  'searchQuery',
  computed(() => runDetail.displayAlert?.query ?? ''),
)
provide('threadDetail', threadDetail)
provide('isThreadViewActive', isThreadViewActive)
provide('isThreadLoading', isThreadLoading)
provide('threadError', threadError)

// Sorted results
const sortedResults = computed(() => {
  return sortResults(runDetail.displayResults, runDetail.currentSort)
})

function toggleCanvas() {
  runDetail.toggleCanvas()
}

function handleSaveResult(resultId: string) {
  console.log('Save result:', resultId)
  showSuccessToast('Saved to Library', 'Result saved successfully')
}

async function handleResultClick(result: any) {
  const threadSources: ThreadSource[] = ['reddit', 'hackernews', 'producthunt']
  if (!threadSources.includes(result.source)) {
    return
  }

  if (!runDetail.canvasOpen.value) {
    runDetail.canvasOpen.value = true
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

function handleBack() {
  router.back()
}

function handleResize() {
  windowWidth.value = window.innerWidth
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
  runDetail.fetchRunDetail(alertId.value, runId.value)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
})

watch(
  [() => route.params.alertId, () => route.params.runId],
  ([newAlertId, newRunId]) => {
    if (newAlertId && newRunId) {
      runDetail.fetchRunDetail(newAlertId as string, newRunId as string)
    }
  },
)
</script>

<template>
  <!-- Canvas split wrapper -->
  <div
    class="transition-all duration-500 ease-out"
    :style="runDetail.canvasOpen && windowWidth >= 1280 ? { marginRight: `${runDetail.canvasWidth}vw` } : {}"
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
              {{ runDetail.displayAlert?.name ?? 'Alert' }}
            </router-link>
            <ChevronRight :size="14" class="text-tertiary" />
            <span class="text-primary font-medium truncate max-w-[200px]">{{
              runDetail.breadcrumbTitle
            }}</span>
          </div>

          <!-- Canvas Toggle Button -->
          <button
            @click="toggleCanvas"
            class="w-9 h-9 rounded-full flex items-center justify-center transition-all"
            :class="[
              runDetail.canvasOpen
                ? 'bg-strata-800 text-mint'
                : 'bg-strata-800 hover:bg-strata-700 text-secondary hover:text-primary',
            ]"
            aria-label="Toggle canvas"
          >
            <PanelRight :size="18" />
          </button>
        </div>
      </template>

      <!-- Main Content -->
      <div class="space-y-6 max-w-5xl mx-auto px-2 md:px-0">
        <!-- Loading skeleton -->
        <div v-if="runDetail.loading" class="space-y-4">
          <div class="h-10 bg-strata-850 rounded-xl animate-pulse" />
          <div class="h-40 bg-strata-850 rounded-xl animate-pulse" />
        </div>

        <!-- Error state -->
        <div v-else-if="runDetail.error" class="flex flex-col items-center justify-center py-16 px-4 text-center">
          <div class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4">
            <Trash2 :size="24" class="text-error" />
          </div>
          <h3 class="text-base font-medium text-primary mb-1">Failed to load run</h3>
          <p class="text-sm text-secondary">{{ runDetail.error }}</p>
          <button
            @click="handleBack"
            class="mt-4 px-4 py-2 bg-strata-800 hover:bg-strata-700 text-sm font-medium rounded-lg transition-colors"
          >
            <ChevronLeft :size="14" class="inline mr-1" />
            Go back
          </button>
        </div>

        <!-- Run loaded -->
        <template v-else-if="runDetail.displayRun">
          <!-- Run Header -->
          <div class="space-y-4">
            <!-- Title row -->
            <div class="flex items-start justify-between gap-4">
              <div>
                <h2 class="text-lg font-semibold text-primary">{{ runDetail.displayAlert?.name }}</h2>
                <p class="text-sm text-secondary mt-0.5">
                  <span>{{ runDetail.breadcrumbTitle }}</span>
                  <span class="text-tertiary mx-2">•</span>
                  <span v-if="runDetail.displayRun.execution_time_ms" class="text-xs text-tertiary">
                    {{ (runDetail.displayRun.execution_time_ms / 1000).toFixed(1) }}s
                  </span>
                </p>
              </div>
              <div
                class="px-3 py-1.5 rounded-lg text-sm font-medium"
                :class="{
                  'bg-mint/10 text-mint': runDetail.displayRun.status === 'success',
                  'bg-yellow-500/10 text-yellow-500': runDetail.displayRun.status === 'no_results',
                  'bg-error/10 text-error': runDetail.displayRun.status === 'error',
                }"
              >
                {{ runDetail.displayRun.status === 'success' ? 'Success' : runDetail.displayRun.status === 'no_results' ? 'No results' : 'Error' }}
              </div>
            </div>

            <!-- Run metadata -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div class="px-4 py-3 bg-strata-850 rounded-xl border border-strata-800">
                <p class="text-xs text-tertiary font-medium uppercase tracking-wide mb-1">Results Found</p>
                <p class="text-lg font-semibold text-primary">{{ runDetail.displayRun.results_found }}</p>
              </div>
              <div class="px-4 py-3 bg-strata-850 rounded-xl border border-strata-800">
                <p class="text-xs text-tertiary font-medium uppercase tracking-wide mb-1">Sent</p>
                <p class="text-lg font-semibold text-primary">{{ runDetail.displayRun.results_sent }}</p>
              </div>
              <div class="px-4 py-3 bg-strata-850 rounded-xl border border-strata-800">
                <p class="text-xs text-tertiary font-medium uppercase tracking-wide mb-1">Sources</p>
                <p class="text-lg font-semibold text-primary">{{ runDetail.displayAlert?.sources.join(', ') ?? '—' }}</p>
              </div>
              <div class="px-4 py-3 bg-strata-850 rounded-xl border border-strata-800">
                <p class="text-xs text-tertiary font-medium uppercase tracking-wide mb-1">Mode</p>
                <p class="text-lg font-semibold text-primary capitalize">{{ runDetail.displayAlert?.mode ?? '—' }}</p>
              </div>
            </div>

            <!-- Keywords -->
            <div v-if="runDetail.keywords.length > 0" class="flex flex-wrap gap-2">
              <span
                v-for="(kw, idx) in runDetail.keywords"
                :key="idx"
                class="inline-flex items-center px-2.5 py-1 bg-strata-800 border border-strata-700 text-primary text-xs font-medium rounded-2xl"
              >
                {{ kw }}
              </span>
            </div>
          </div>

          <!-- Search Action Bar -->
          <SearchActionBar
            v-model:currentSort="runDetail.currentSort"
            :has-results="sortedResults.length > 0"
            :sort-options="runDetail.sortOptions"
            :canvas-open="runDetail.canvasOpen"
            @toggle-canvas="toggleCanvas"
          />

          <!-- Results List -->
          <div v-if="sortedResults.length > 0" class="space-y-0">
            <SearchResultItem
              v-for="result in sortedResults"
              :key="result.id"
              :result="result"
              :keywords="runDetail.keywords"
              :active-result-id="activeResultId"
              @save="handleSaveResult"
              @click="handleResultClick"
            />
          </div>

          <!-- Empty State (no results in run) -->
          <div v-else class="flex flex-col items-center justify-center py-16 px-4 text-center">
            <div class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4">
              <PanelRight :size="24" class="text-tertiary" />
            </div>
            <h3 class="text-base font-medium text-primary mb-1">No results in this run</h3>
            <p class="text-sm text-secondary max-w-sm">
              {{ runDetail.displayRun.status === 'no_results' ? 'No results matched the alert criteria.' : 'Results were found but not stored.' }}
            </p>
          </div>
        </template>

        <!-- Not found -->
        <div v-else class="flex flex-col items-center justify-center py-16 px-4 text-center">
          <div class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4">
            <Trash2 :size="24" class="text-tertiary" />
          </div>
          <h3 class="text-base font-medium text-primary mb-1">Run not found</h3>
          <p class="text-sm text-secondary">This run doesn't exist or has been deleted.</p>
        </div>
      </div>
    </AppLayout>

    <!-- Canvas Panel -->
    <SearchCanvasPanel
      v-model:activeTab="runDetail.activeCanvasTab"
      :open="runDetail.canvasOpen"
      :window-width="windowWidth"
      :canvas-width="runDetail.canvasWidth"
      :tabs="runDetail.canvasTabs"
      :search-sources="runDetail.displayAlert?.sources ?? []"
      :search-keywords="runDetail.keywords"
      :thread-detail="threadDetail"
      :is-thread-view-active="isThreadViewActive"
      :is-thread-loading="isThreadLoading"
      :thread-error="threadError"
      @close="runDetail.canvasOpen = false"
      @thread-back="handleThreadBack"
      @thread-retry="handleThreadRetry"
    />
  </div>
</template>
