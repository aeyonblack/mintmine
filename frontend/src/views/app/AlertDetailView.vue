<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch, provide } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { PanelRight, Trash2, ChevronRight } from 'lucide-vue-next'
import AppLayout from '@/layouts/AppLayout.vue'
import SearchActionBar from '@/components/search/SearchActionBar.vue'
import SearchResultItem from '@/components/search/SearchResultItem.vue'
import SearchCanvasPanel from '@/components/search/SearchCanvasPanel.vue'
import { useToast } from '@/composables/useToast'
import { useThreadDetail } from '@/composables/useThreadDetail'
import { sortResults, SORT_OPTIONS } from '@/utils/sortResults'
import type { ThreadSource } from '@/types/thread'
import type { NormalizedResult } from '@/types/search'

/**
 * Alert Detail View
 * Shows search results for a specific alert with analysis canvas
 */

const route = useRoute()
const router = useRouter()
const { success: showSuccessToast } = useToast()

// Get alert ID from route
const alertId = computed(() => route.params.id as string)
const isAllAlerts = computed(() => alertId.value === 'all')

// Mock alert data (in production, fetch from API based on alertId)
const alert = ref({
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
})

// For "all alerts" view, use combined data
const displayAlert = computed(() => {
  if (isAllAlerts.value) {
    return {
      id: 'all',
      name: 'All Alerts',
      query: 'Combined results from all alerts',
      mode: 'keyword' as const,
      keywords: ['saas', 'marketing', 'tools', 'ai', 'productivity', 'startup'],
      sources: ['reddit', 'hackernews', 'producthunt'],
      channels: ['email'],
      frequency: 'daily' as const,
      nextAlert: '2026-02-02T09:00:00',
      status: 'active' as const,
      mentions: 203,
    }
  }
  return alert.value
})

// Mock search results for single alert
const singleAlertResults: NormalizedResult[] = [
  {
    id: 'reddit_1a2b3c',
    source_id: '1a2b3c',
    result_type: 'post',
    title: 'Best SaaS marketing tools for 2026?',
    content:
      'Looking for recommendations on the best SaaS marketing tools. Currently using HubSpot but want to explore alternatives. What do you use?',
    source: 'reddit',
    date: '2026-01-28T10:30:00',
    author: 'saas_founder',
    engagement: {
      upvotes: 142,
      comments: 38,
    },
    metadata: {
      subreddit: 'SaaS',
    },
  },
  {
    id: 'hackernews_39876543',
    source_id: '39876543',
    result_type: 'story',
    title: 'Show HN: We built a new marketing analytics platform',
    content:
      'After years of using various marketing tools, we decided to build our own. Here is what we learned about marketing automation and analytics.',
    source: 'hackernews',
    date: '2026-01-27T14:20:00',
    author: 'tech_builder',
    engagement: {
      upvotes: 89,
      comments: 24,
    },
    metadata: {},
  },
  {
    id: 'producthunt_mkt2026',
    source_id: 'mkt2026',
    result_type: 'product',
    title: 'Marketing Tool Stack 2026',
    content:
      'Sharing our complete marketing tool stack. We use various SaaS tools for analytics, email, social media, and more.',
    source: 'producthunt',
    date: '2026-01-26T09:15:00',
    author: 'product_hunter',
    engagement: {
      upvotes: 234,
      comments: 56,
    },
    metadata: {},
  },
  {
    id: 'reddit_4d5e6f',
    source_id: '4d5e6f',
    result_type: 'post',
    title: 'SaaS Marketing Automation - Worth it?',
    content:
      'Considering investing in marketing automation for our SaaS product. Has anyone seen real ROI from these tools? What tools do you recommend?',
    source: 'reddit',
    date: '2026-01-25T16:45:00',
    author: 'startup_ceo',
    engagement: {
      upvotes: 67,
      comments: 19,
    },
    metadata: {
      subreddit: 'startups',
    },
  },
  {
    id: 'hackernews_39123456',
    source_id: '39123456',
    result_type: 'story',
    title: 'The State of SaaS Marketing in 2026',
    content:
      'An analysis of the most effective marketing strategies for SaaS companies this year. Data-driven insights from 500+ SaaS companies.',
    source: 'hackernews',
    date: '2026-01-24T11:30:00',
    author: 'data_analyst',
    engagement: {
      upvotes: 156,
      comments: 42,
    },
    metadata: {},
  },
]

// Additional results for "all alerts" view
const allAlertsResults: NormalizedResult[] = [
  ...singleAlertResults,
  {
    id: 'reddit_ai001',
    source_id: 'ai001',
    result_type: 'post',
    title: 'Best AI tools for productivity in 2026',
    content:
      "What AI tools are you using to boost your productivity? I'm looking for recommendations for writing, coding, and research.",
    source: 'reddit',
    date: '2026-01-29T14:20:00',
    author: 'tech_enthusiast',
    engagement: {
      upvotes: 298,
      comments: 76,
    },
    metadata: {
      subreddit: 'productivity',
    },
  },
  {
    id: 'hackernews_startup99',
    source_id: 'startup99',
    result_type: 'story',
    title: 'Startup funding trends Q1 2026',
    content:
      "Analysis of funding trends this quarter. Series A rounds are up 40%, seed funding slowing down. What we're seeing in the market.",
    source: 'hackernews',
    date: '2026-01-28T08:15:00',
    author: 'vc_analyst',
    engagement: {
      upvotes: 187,
      comments: 53,
    },
    metadata: {},
  },
  {
    id: 'producthunt_dev123',
    source_id: 'dev123',
    result_type: 'product',
    title: 'Developer Tools That Changed My Workflow',
    content:
      "Sharing my essential developer tools that 10x'd my productivity. From terminal multiplexers to AI code assistants.",
    source: 'producthunt',
    date: '2026-01-27T11:00:00',
    author: 'senior_dev',
    engagement: {
      upvotes: 412,
      comments: 89,
    },
    metadata: {},
  },
  {
    id: 'reddit_ecomm456',
    source_id: 'ecomm456',
    result_type: 'post',
    title: 'E-commerce platforms comparison for small business',
    content:
      'Comparing Shopify, WooCommerce, and BigCommerce for my small business. Which platform offers the best value?',
    source: 'reddit',
    date: '2026-01-26T16:30:00',
    author: 'small_biz_owner',
    engagement: {
      upvotes: 95,
      comments: 34,
    },
    metadata: {
      subreddit: 'smallbusiness',
    },
  },
  {
    id: 'hackernews_remote789',
    source_id: 'remote789',
    result_type: 'story',
    title: 'The future of remote work in 2026',
    content:
      "Remote work trends are shifting. Companies are finding the right balance between remote and in-office. Here's what the data shows.",
    source: 'hackernews',
    date: '2026-01-25T09:45:00',
    author: 'hr_director',
    engagement: {
      upvotes: 223,
      comments: 67,
    },
    metadata: {},
  },
]

// Mock search results (in production, fetch from API based on alert)
const searchResults = computed(() => {
  return isAllAlerts.value ? allAlertsResults : singleAlertResults
})

// Thread detail composable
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

// Canvas state
const canvasOpen = ref(false)
const canvasWidth = ref(50) // Match SearchView: 50% width
const windowWidth = ref(window.innerWidth)
const activeTab = ref('trends')

const canvasTabs = [
  { id: 'trends', label: 'Trends' },
  { id: 'sources', label: 'Sources' },
  { id: 'keywords', label: 'Keywords' },
]

// Provide search results for canvas panel
provide('searchResults', searchResults)
provide(
  'totalResults',
  computed(() => searchResults.value.length),
)
provide(
  'searchQuery',
  computed(() => displayAlert.value.query),
)

// Provide thread state for canvas panel
provide('threadDetail', threadDetail)
provide('isThreadViewActive', isThreadViewActive)
provide('isThreadLoading', isThreadLoading)
provide('threadError', threadError)

// Sort state - use same options as SearchView
const currentSort = ref('Most Relevant')
const sortOptions = SORT_OPTIONS

// Sorted results
const sortedResults = computed(() => {
  return sortResults(searchResults.value, currentSort.value)
})

// Breadcrumb title
const breadcrumbTitle = computed(() => {
  return isAllAlerts.value ? 'All Alerts' : displayAlert.value.name
})

function toggleCanvas() {
  canvasOpen.value = !canvasOpen.value
}

function handleSaveResult(resultId: string) {
  console.log('Save result:', resultId)
  showSuccessToast('Saved to Library', 'Result saved successfully')
}

async function handleResultClick(result: any) {
  // Only open for sources that support thread view
  const threadSources: ThreadSource[] = ['reddit', 'hackernews', 'producthunt']
  if (!threadSources.includes(result.source)) {
    return
  }

  // Open canvas if not already open
  if (!canvasOpen.value) {
    canvasOpen.value = true
  }

  // Use source_id (original ID) not id (which is prefixed with source)
  const itemId = result.source_id || result.id
  await selectResult(itemId, result.source as ThreadSource)
}

function handleThreadBack() {
  closeThreadView()
}

function handleThreadRetry() {
  retryThreadFetch()
}

function handleDeleteAlert() {
  // Cannot delete "all alerts" view
  if (isAllAlerts.value) {
    return
  }
  // Show confirmation and delete
  if (confirm(`Are you sure you want to delete "${displayAlert.value.name}"?`)) {
    showSuccessToast('Alert Deleted', 'Successfully deleted alert')
    router.push('/app/alerts')
  }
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

// Update alert when route changes
watch(
  () => route.params.id,
  (newId) => {
    if (newId) {
      // In production, fetch alert and results based on newId
      console.log('Loading alert:', newId)
    }
  },
  { immediate: true },
)
</script>

<template>
  <!-- Canvas split wrapper - matches SearchView behavior -->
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

      <!-- Main Content -->
      <div class="space-y-6 max-w-5xl mx-auto px-2 md:px-0">
        <!-- Search Action Bar with Delete Button -->
        <SearchActionBar
          v-model:currentSort="currentSort"
          :has-results="searchResults.length > 0"
          :sort-options="sortOptions"
          :canvas-open="canvasOpen"
          :hide-canvas-toggle="true"
          @toggle-canvas="toggleCanvas"
        >
          <!-- Override create-alert slot with delete button (hide for "all alerts" view) -->
          <template #create-alert>
            <button
              v-if="!isAllAlerts"
              @click="handleDeleteAlert"
              class="flex bg-strata-800 items-center gap-2 px-4 py-2 rounded-xl transition-all hover:bg-strata-700"
            >
              <Trash2 :size="16" />
              <span class="text-sm font-medium">Delete Alert</span>
            </button>
          </template>
        </SearchActionBar>

        <!-- Search Results List -->
        <div v-if="sortedResults.length > 0" class="space-y-0">
          <SearchResultItem
            v-for="result in sortedResults"
            :key="result.id"
            :result="result"
            :keywords="displayAlert.mode === 'keyword' ? displayAlert.keywords : []"
            :active-result-id="activeResultId"
            @save="handleSaveResult"
            @click="handleResultClick"
          />
        </div>

        <!-- Empty State -->
        <div v-else class="flex flex-col items-center justify-center py-16 px-4 text-center">
          <div
            class="w-16 h-16 rounded-full bg-strata-850 border border-strata-800 flex items-center justify-center mb-4"
          >
            <PanelRight :size="24" class="text-tertiary" />
          </div>
          <h3 class="text-base font-medium text-primary mb-1">No results yet</h3>
          <p class="text-sm text-secondary max-w-sm">
            We haven't found any mentions matching this alert yet. Check back later!
          </p>
        </div>
      </div>
    </AppLayout>

    <!-- Canvas Panel -->
    <SearchCanvasPanel
      v-model:activeTab="activeTab"
      :open="canvasOpen"
      :window-width="windowWidth"
      :canvas-width="canvasWidth"
      :tabs="canvasTabs"
      :search-sources="displayAlert.sources"
      :search-keywords="displayAlert.mode === 'keyword' ? displayAlert.keywords : []"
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
