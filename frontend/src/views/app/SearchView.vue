<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import AppLayout from '@/layouts/AppLayout.vue'
import SearchResultItem from '@/components/search/SearchResultItem.vue'
import {
  ChevronRight,
  ChevronDown,
  Check,
  ArrowUp,
  Feather,
  Hash,
  Plus,
  ChevronRight as ChevronRightIcon,
  Bell,
  BellRing,
  Layout,
  Bookmark,
  Share2,
  X,
} from 'lucide-vue-next'
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import AppStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import GooglePlayIcon from '@/assets/google-play-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'

/**
 * MintMine Search - Claude Inspired Design
 * Premium search interface with nested menus and stacked source icons
 * Uses MintMine Design System for consistent styling
 */

// Search state
const searchQuery = ref('')
const keywords = ref<string[]>([])
const currentKeyword = ref('')
const sourcesOpen = ref(false)
const modePopupOpen = ref(false)
const subredditOpen = ref(false)
const subredditSearch = ref('')

// Popup positions
const sourcesPopupPos = ref({ top: 0, left: 0 })
const subredditPopupPos = ref({ top: 0, left: 0 })
const sortPopupPos = ref({ top: 0, left: 0 })

// Refs for buttons
const sourcesButtonRef = ref<HTMLElement | null>(null)
const subredditButtonRef = ref<HTMLElement | null>(null)
const sortButtonRef = ref<HTMLElement | null>(null)

// Available sources with brand icons
const availableSources = [
  {
    id: 'reddit',
    name: 'Reddit',
    icon: RedditIcon,
    iconType: 'image',
  },
  {
    id: 'hackernews',
    name: 'Hacker News',
    icon: 'hn',
    iconType: 'svg',
  },
  {
    id: 'producthunt',
    name: 'Product Hunt',
    icon: ProductHuntIcon,
    iconType: 'image',
  },
  {
    id: 'appstore',
    name: 'App Store',
    icon: AppStoreIcon,
    iconType: 'image',
  },
  {
    id: 'googleplay',
    name: 'Google Play',
    icon: GooglePlayIcon,
    iconType: 'image',
  },
]

// Selected sources (start with Reddit selected)
const selectedSources = ref<string[]>(['reddit'])

// Search modes
const searchModes = [
  {
    id: 'keyword',
    name: 'Keyword',
    description: 'Search using keywords separated by semicolons',
    icon: Hash,
  },
  {
    id: 'conversation',
    name: 'Conversation',
    description: 'Ask questions in natural language',
    icon: Feather,
  },
]

const selectedMode = ref('conversation')

// Popular subreddits
const popularSubreddits = [
  'AskReddit',
  'programming',
  'webdev',
  'javascript',
  'learnprogramming',
  'technology',
  'startups',
  'Entrepreneur',
  'smallbusiness',
  'marketing',
  'SaaS',
  'productivity',
]

const selectedSubreddits = ref<string[]>([])

// Search results state
const searchResults = ref<unknown[]>([])
const hasSearched = ref(false)
const currentSort = ref('Most Relevant')
const sortDropdownOpen = ref(false)
const filterPanelOpen = ref(false)
const isTracking = ref(false)
const sortOptions = ['Most Relevant', 'Newest', 'Oldest', 'Most Discussed']

// Canvas panel state
const canvasOpen = ref(false)
const windowWidth = ref(window.innerWidth)
const canvasWidth = 50 // Fixed 50% width
const canvasTabs = [
  { id: 'trends', label: 'Trends' },
  { id: 'sources', label: 'Sources' },
  { id: 'audience', label: 'Audience' },
  { id: 'keywords', label: 'Keywords' },
]
const activeCanvasTab = ref(canvasTabs[0]?.id ?? 'trends')

// Handle window resize
const handleWindowResize = () => {
  windowWidth.value = window.innerWidth
}

// Computed
const isRedditSelected = computed(() => selectedSources.value.includes('reddit'))

const searchKeywords = computed(() => {
  if (selectedMode.value === 'keyword') {
    return keywords.value
  }
  // For conversation mode, extract potential keywords (simplified)
  return searchQuery.value.split(' ').filter((w) => w.length > 3)
})

const currentPlaceholder = computed(() => {
  if (selectedMode.value === 'keyword') {
    return 'Enter keywords separated by semicolons (e.g. project management; productivity)'
  }
  return 'How can I help you today?'
})

const currentModeName = computed(() => {
  const mode = searchModes.find((m) => m.id === selectedMode.value)
  return mode?.name || 'Mode'
})

const filteredSubreddits = computed(() => {
  if (!subredditSearch.value) return popularSubreddits
  return popularSubreddits.filter((sub) =>
    sub.toLowerCase().includes(subredditSearch.value.toLowerCase()),
  )
})

const selectedSourcesData = computed(() => {
  return selectedSources.value
    .map((id) => availableSources.find((s) => s.id === id))
    .filter(Boolean)
})

const subredditButtonText = computed(() => {
  if (selectedSubreddits.value.length === 0) {
    return 'All Subreddits'
  } else if (selectedSubreddits.value.length === 1) {
    return `r/${selectedSubreddits.value[0]}`
  } else {
    return `${selectedSubreddits.value.length} Subreddits`
  }
})

// Compact version for smaller screens
const subredditButtonTextCompact = computed(() => {
  if (selectedSubreddits.value.length === 0) {
    return 'All'
  } else {
    return `${selectedSubreddits.value.length}`
  }
})

const canSearch = computed(() => {
  if (selectedMode.value === 'keyword') {
    return keywords.value.length > 0 || currentKeyword.value.trim().length > 0
  }
  return searchQuery.value.trim().length > 0
})

// Methods
const toggleSource = (sourceId: string) => {
  const index = selectedSources.value.indexOf(sourceId)
  if (index > -1) {
    selectedSources.value.splice(index, 1)
  } else {
    selectedSources.value.push(sourceId)
  }
}

const isSourceSelected = (sourceId: string) => {
  return selectedSources.value.includes(sourceId)
}

const selectMode = (modeId: string) => {
  selectedMode.value = modeId
  modePopupOpen.value = false
  sourcesOpen.value = false

  // Clear inputs when switching modes
  if (modeId === 'keyword') {
    searchQuery.value = ''
  } else {
    keywords.value = []
    currentKeyword.value = ''
  }
}

const toggleSubreddit = (subreddit: string) => {
  if (subreddit === '') {
    // Toggle "All Subreddits" - clear all selections
    selectedSubreddits.value = []
  } else {
    const index = selectedSubreddits.value.indexOf(subreddit)
    if (index > -1) {
      selectedSubreddits.value.splice(index, 1)
    } else {
      selectedSubreddits.value.push(subreddit)
    }
  }
}

const isSubredditSelected = (subreddit: string) => {
  if (subreddit === '') {
    return selectedSubreddits.value.length === 0
  }
  return selectedSubreddits.value.includes(subreddit)
}

// Keyword management
const addKeyword = () => {
  const keyword = currentKeyword.value.trim()
  if (keyword) {
    keywords.value.push(keyword)
    currentKeyword.value = ''
  }
}

const removeKeyword = (index: number) => {
  keywords.value.splice(index, 1)
}

const handleKeywordInput = (event: KeyboardEvent) => {
  if (event.key === ';') {
    event.preventDefault()
    addKeyword()
  } else if (
    event.key === 'Backspace' &&
    currentKeyword.value === '' &&
    keywords.value.length > 0
  ) {
    event.preventDefault()
    keywords.value.pop()
  }
}

const handleSearch = () => {
  if (!canSearch.value) return

  let query = searchQuery.value
  if (selectedMode.value === 'keyword') {
    // Add current keyword if any
    const allKeywords = [...keywords.value]
    if (currentKeyword.value.trim()) {
      allKeywords.push(currentKeyword.value.trim())
    }
    query = allKeywords.join('; ')
  }

  console.log('Search:', {
    query,
    sources: selectedSources.value,
    mode: selectedMode.value,
    subreddits: selectedSubreddits.value,
  })

  hasSearched.value = true

  // TODO: Replace with actual API call
  // Mock results for demonstration
  searchResults.value = generateMockResults()
}

// Mock data generator (remove when API is ready)
const generateMockResults = () => {
  const mockData = []
  const sources = selectedSources.value

  if (sources.includes('reddit')) {
    mockData.push(
      {
        id: 'reddit-1',
        source: 'reddit',
        title: 'Best project management tools for remote teams',
        content:
          'I have been using Asana for project management but finding it too complex for our small team of 5. Looking for something simple yet powerful enough to handle multiple projects. Any recommendations?',
        metadata: {
          subreddit: 'projectmanagement',
          author: 'remote_worker_123',
          upvotes: 247,
          comments: 83,
          date: '2024-01-10',
        },
      },
      {
        id: 'reddit-2',
        source: 'reddit',
        title: 'Why do all PM tools feel bloated these days?',
        content:
          'Seems like every project management tool tries to do everything. I just need task lists, deadlines, and collaboration. Why is this so hard to find?',
        metadata: {
          subreddit: 'SaaS',
          author: 'minimalist_pm',
          upvotes: 892,
          comments: 234,
          date: '2024-01-09',
        },
      },
      {
        id: 'reddit-3',
        source: 'reddit',
        title: 'Finally found a tool that works for our startup',
        content:
          'After trying 10+ project management apps, we found one that fits perfectly. Clean UI, fast performance, and great mobile apps. Game changer for our distributed team.',
        metadata: {
          subreddit: 'startups',
          author: 'founder_life',
          upvotes: 1534,
          comments: 412,
          date: '2024-01-08',
        },
      },
      {
        id: 'reddit-4',
        source: 'reddit',
        title: 'The project management tool paradox',
        content:
          'We spend more time managing our project management tool than actually managing projects. Does anyone else feel this way? Looking for dead simple alternatives.',
        metadata: {
          subreddit: 'productivity',
          author: 'efficiency_guru',
          upvotes: 3241,
          comments: 678,
          date: '2024-01-07',
        },
      },
    )
  }

  if (sources.includes('hackernews')) {
    mockData.push(
      {
        id: 'hn-1',
        source: 'hackernews',
        title: 'Show HN: Built a minimal project tracking tool',
        content:
          'After struggling with bloated PM tools, I built a minimal alternative focused on simplicity. Would love feedback from the community.',
        metadata: {
          author: 'builder_dev',
          points: 342,
          comments: 127,
          date: '2024-01-09',
        },
      },
      {
        id: 'hn-2',
        source: 'hackernews',
        title: 'The state of project management in 2024',
        content:
          'Interesting article analyzing why most PM tools fail to meet user needs. Too much complexity, not enough focus on core workflows.',
        metadata: {
          author: 'tech_analyst',
          points: 1247,
          comments: 342,
          date: '2024-01-08',
        },
      },
      {
        id: 'hn-3',
        source: 'hackernews',
        title: 'Ask HN: What project management tool does your team use?',
        content:
          'Curious what the HN community uses for project management. Bonus points if it is self-hosted and privacy-focused.',
        metadata: {
          author: 'privacy_dev',
          points: 567,
          comments: 289,
          date: '2024-01-06',
        },
      },
    )
  }

  if (sources.includes('producthunt')) {
    mockData.push(
      {
        id: 'ph-1',
        source: 'producthunt',
        title: 'TaskFlow - Minimal Project Management',
        content:
          'A beautiful, simple project management tool for small teams. No bloat, just what you need.',
        metadata: {
          upvotes: 892,
          comments: 45,
          date: '2024-01-08',
          tagline: 'Project management without the complexity',
        },
      },
      {
        id: 'ph-2',
        source: 'producthunt',
        title: 'ProjectLite - Lightweight Team Collaboration',
        content:
          'Stop fighting with complex tools. ProjectLite gives you exactly what you need to manage projects and nothing more.',
        metadata: {
          upvotes: 1456,
          comments: 87,
          date: '2024-01-07',
          tagline: 'Simple collaboration for modern teams',
        },
      },
    )
  }

  if (sources.includes('googleplay')) {
    mockData.push(
      {
        id: 'gp-1',
        source: 'googleplay',
        title: 'Great app but needs better project views',
        content:
          'The app is really good for task management but the project overview is lacking. Would love to see a kanban view or timeline view for better project visualization.',
        metadata: {
          rating: 4,
          author: 'Alex M.',
          date: '2024-01-07',
          appName: 'TaskMaster Pro',
          verified: true,
        },
      },
      {
        id: 'gp-2',
        source: 'googleplay',
        title: 'Finally a PM tool that makes sense!',
        content:
          'Been using this for 3 months now and my team loves it. The mobile app is super responsive and syncs perfectly with desktop. Highly recommend for remote teams.',
        metadata: {
          rating: 5,
          author: 'Jennifer R.',
          date: '2024-01-06',
          appName: 'TeamFlow',
          verified: true,
        },
      },
      {
        id: 'gp-3',
        source: 'googleplay',
        title: 'Good but notifications are broken',
        content:
          'The app itself is decent for managing projects but I keep missing deadlines because notifications are unreliable. Fix this and it would be 5 stars.',
        metadata: {
          rating: 3,
          author: 'David L.',
          date: '2024-01-05',
          appName: 'ProjectHub',
          verified: false,
        },
      },
    )
  }

  if (sources.includes('appstore')) {
    mockData.push(
      {
        id: 'as-1',
        source: 'appstore',
        title: 'Perfect for small teams',
        content:
          'We switched from Jira to this app and productivity has increased. The simple interface makes it easy for everyone to use without training.',
        metadata: {
          rating: 5,
          author: 'Sarah K.',
          date: '2024-01-06',
          appName: 'TeamSync',
          verified: true,
        },
      },
      {
        id: 'as-2',
        source: 'appstore',
        title: 'Best project app on iOS',
        content:
          'Love how clean and intuitive this is. The widgets are super helpful and I can see my tasks right from the home screen. Worth every penny!',
        metadata: {
          rating: 5,
          author: 'Michael B.',
          date: '2024-01-05',
          appName: 'FlowTask',
          verified: true,
        },
      },
      {
        id: 'as-3',
        source: 'appstore',
        title: 'Great potential but needs polish',
        content:
          'The core features are solid but the app crashes occasionally when syncing large projects. Customer support is responsive though. Excited to see where this goes.',
        metadata: {
          rating: 4,
          author: 'Emma T.',
          date: '2024-01-04',
          appName: 'QuickProject',
          verified: true,
        },
      },
    )
  }

  return mockData
}

// Action handlers
const handleTrackKeywords = () => {
  isTracking.value = !isTracking.value
  console.log('Track keywords:', searchKeywords.value, 'Tracking:', isTracking.value)
  // TODO: Implement keyword tracking API call
}

const toggleSortDropdown = () => {
  if (!sortButtonRef.value) return

  if (!sortDropdownOpen.value) {
    const rect = sortButtonRef.value.getBoundingClientRect()
    sortPopupPos.value = {
      top: rect.bottom + 10,
      left: rect.left,
    }
  }

  sortDropdownOpen.value = !sortDropdownOpen.value
  sourcesOpen.value = false
  modePopupOpen.value = false
  subredditOpen.value = false
}

const selectSortOption = (option: string) => {
  currentSort.value = option
  sortDropdownOpen.value = false
}

const toggleFilterPanel = () => {
  canvasOpen.value = !canvasOpen.value
}

const closeCanvas = () => {
  canvasOpen.value = false
}

const handleSaveResult = (resultId: string) => {
  console.log('Save result:', resultId)
  // TODO: Implement save to library
}

// Toggle sources popup with proper positioning
const toggleSourcesPopup = () => {
  if (!sourcesButtonRef.value) return

  if (!sourcesOpen.value) {
    const rect = sourcesButtonRef.value.getBoundingClientRect()
    sourcesPopupPos.value = {
      top: rect.bottom + 10, // Position below button with gap
      left: rect.left,
    }
  }

  sourcesOpen.value = !sourcesOpen.value
  modePopupOpen.value = false // Close mode popup when toggling main popup
}

// Toggle mode popup
const toggleModePopup = (event: Event) => {
  event.stopPropagation()
  modePopupOpen.value = !modePopupOpen.value
}

// Toggle subreddit popup with proper positioning
const toggleSubredditPopup = () => {
  if (!subredditButtonRef.value) return

  if (!subredditOpen.value) {
    const rect = subredditButtonRef.value.getBoundingClientRect()
    subredditPopupPos.value = {
      top: rect.bottom + 10, // Position below button with gap
      left: rect.left,
    }
  }

  subredditOpen.value = !subredditOpen.value
}

// Click outside handlers
const handleClickOutside = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (!target.closest('.dropdown-sources')) {
    sourcesOpen.value = false
    modePopupOpen.value = false
  }
  if (!target.closest('.dropdown-subreddit')) subredditOpen.value = false
  if (!target.closest('.dropdown-sort')) sortDropdownOpen.value = false
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  window.addEventListener('resize', handleWindowResize)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
  window.removeEventListener('resize', handleWindowResize)
})
</script>

<template>
  <div
    class="transition-all duration-500 ease-out"
    :style="canvasOpen && windowWidth >= 1280 ? { marginRight: `${canvasWidth}vw` } : {}"
  >
    <AppLayout>
      <!-- Breadcrumbs -->
      <template #breadcrumbs>
        <div class="flex items-center gap-1.5 text-sm">
          <span class="text-tertiary">Home</span>
          <ChevronRight :size="14" class="text-subtle" />
          <span class="text-primary font-medium">Search</span>
        </div>
      </template>

      <!-- Page Header -->
      <template #page-header>
        <Transition
          enter-active-class="transition-all duration-500 ease-out"
          leave-active-class="transition-all duration-500 ease-out"
          enter-from-class="opacity-0 -translate-y-4"
          leave-to-class="opacity-0 -translate-y-4"
        >
          <div v-if="!hasSearched" class="mb">
            <h1 class="text-3xl font-medium text-primary mb-2">Search</h1>
            <p class="text-tertiary">Discover insights across platforms</p>
          </div>
        </Transition>
      </template>

      <!-- Main Content - Fixed height with scroll only for results -->
      <div class="flex flex-col min-h-full max-w-5xl mx-auto px-2 md:px-0">
        <!-- Fixed Search Container - Claude Inspired -->
        <div class="shrink-0 bg-base pt-2 md:pt-4 sticky top-0 z-30">
          <!-- Main Input Card -->
          <div
            class="bg-strata-800 rounded-2xl md:rounded-3xl border border-base shadow-2xl shadow-black/20 overflow-visible relative"
          >
            <!-- Input Area -->
            <div class="relative">
              <!-- Keyword Mode: Chips + Input -->
              <div
                v-if="selectedMode === 'keyword'"
                class="px-3 md:px-4 pt-3 md:pt-4 pb-2 min-h-[60px] flex flex-wrap items-center gap-2"
              >
                <!-- Keyword Chips -->
                <div
                  v-for="(keyword, index) in keywords"
                  :key="index"
                  class="badge-keyword animate-in fade-in slide-in-from-left-2 duration-200"
                >
                  <span>{{ keyword }}</span>
                  <button
                    @click="removeKeyword(index)"
                    class="hover:bg-blue-500/30 rounded p-0.5 transition-colors"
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
                      <line x1="18" y1="6" x2="6" y2="18"></line>
                      <line x1="6" y1="6" x2="18" y2="18"></line>
                    </svg>
                  </button>
                </div>

                <!-- Current Input -->
                <input
                  v-model="currentKeyword"
                  type="text"
                  :placeholder="
                    keywords.length === 0 ? currentPlaceholder : 'Add another keyword...'
                  "
                  @keydown="handleKeywordInput"
                  @keydown.enter.exact.prevent="handleSearch"
                  class="flex-1 min-w-[150px] bg-transparent text-primary text-base md:text-lg placeholder:text-muted focus:outline-none"
                />
              </div>

              <!-- Conversation Mode: Textarea -->
              <textarea
                v-else
                v-model="searchQuery"
                :placeholder="currentPlaceholder"
                @keydown.enter.exact.prevent="handleSearch"
                rows="1"
                class="w-full bg-transparent px-3 md:px-4 pt-3 md:pt-4 pb-2 text-primary text-base md:text-lg placeholder:text-muted resize-none focus:outline-none"
                style="field-sizing: content; max-height: 200px"
              />
            </div>

            <!-- Bottom Bar with Controls -->
            <div
              class="px-2 md:px-3 pb-2 flex items-center justify-between gap-1 md:gap-2 border-muted"
            >
              <!-- Left: Add Button, Source Icons, Mode Badge, and Controls -->
              <div
                class="flex items-center gap-2 md:gap-3 overflow-x-auto scrollbar-hide flex-1 min-w-0"
              >
                <!-- Add Sources Button (Leftmost) - Click to Open (Always visible) -->
                <div class="relative dropdown-sources flex-shrink-0">
                  <button
                    ref="sourcesButtonRef"
                    @click.stop="toggleSourcesPopup"
                    class="w-8 h-8 rounded-full bg-strata-700 hover:bg-strata-600 flex items-center justify-center transition-all border border-base hover:border-interactive"
                  >
                    <Plus :size="14" class="md:hidden text-tertiary" />
                    <Plus :size="16" class="hidden md:block text-tertiary" />
                  </button>

                  <!-- Sources Dropdown Menu - Anchored Below Button -->
                  <Teleport to="body">
                    <div
                      v-if="sourcesOpen"
                      class="dropdown-sources fixed bg-elevated border border-base rounded-2xl shadow-2xl overflow-visible z-100"
                      style="min-width: 280px"
                      :style="{
                        top: `${sourcesPopupPos.top}px`,
                        left: `${sourcesPopupPos.left}px`,
                      }"
                    >
                      <div class="p-2 shadow-2xl">
                        <!-- Mode Selection with Click -->
                        <div class="relative">
                          <button
                            @click="toggleModePopup"
                            class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary text-secondary"
                          >
                            <Feather :size="18" class="shrink-0 text-tertiary" />
                            <span class="text-sm flex-1 font-medium">Mode</span>
                            <ChevronRightIcon :size="16" class="text-muted shrink-0" />
                          </button>

                          <!-- Nested Mode Menu -->
                          <div
                            v-if="modePopupOpen"
                            class="absolute left-full top-0 ml-2 min-w-[320px] bg-elevated border border-base rounded-2xl shadow-2xl overflow-hidden z-[110]"
                          >
                            <div class="p-2">
                              <button
                                v-for="mode in searchModes"
                                :key="mode.id"
                                @click="selectMode(mode.id)"
                                class="w-full flex items-start gap-3 px-4 py-3 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary"
                                :class="
                                  selectedMode === mode.id
                                    ? 'text-primary bg-interactive/50'
                                    : 'text-secondary'
                                "
                              >
                                <component
                                  :is="mode.icon"
                                  :size="18"
                                  class="shrink-0 mt-0.5"
                                  :class="selectedMode === mode.id ? 'text-info' : 'text-tertiary'"
                                />
                                <div class="flex-1">
                                  <div class="text-sm font-medium">{{ mode.name }}</div>
                                  <div class="text-xs text-muted mt-0.5">
                                    {{ mode.description }}
                                  </div>
                                </div>
                                <Check
                                  v-if="selectedMode === mode.id"
                                  :size="18"
                                  class="text-info shrink-0 mt-0.5"
                                />
                              </button>
                            </div>
                          </div>
                        </div>

                        <!-- Divider -->
                        <div class="divider-horizontal"></div>

                        <!-- Sources List -->
                        <button
                          v-for="source in availableSources"
                          :key="source.id"
                          @click.stop="toggleSource(source.id)"
                          class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary text-secondary"
                        >
                          <!-- Source Icon -->
                          <div class="w-5 h-5 shrink-0 flex items-center justify-center">
                            <img
                              v-if="source.iconType === 'image'"
                              :src="source.icon"
                              :alt="source.name"
                              class="w-5 h-5 object-contain"
                            />
                            <svg
                              v-else-if="source.icon === 'hn'"
                              viewBox="0 0 24 24"
                              class="w-5 h-5 text-[#FF6600]"
                              fill="currentColor"
                            >
                              <path
                                d="M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"
                              />
                            </svg>
                          </div>
                          <span class="text-sm flex-1 font-medium">{{ source.name }}</span>
                          <div class="w-5 h-5 shrink-0 flex items-center justify-center">
                            <div
                              v-if="isSourceSelected(source.id)"
                              class="w-5 h-5 rounded-md bg-info flex items-center justify-center"
                            >
                              <Check :size="14" class="text-primary" />
                            </div>
                            <div v-else class="w-5 h-5 rounded-md border-2 border-strata-600" />
                          </div>
                        </button>
                      </div>
                    </div>
                  </Teleport>
                </div>

                <!-- Selected Source Icons - Stacked (Hidden on screens < 13 inch) -->
                <div
                  v-if="selectedSourcesData.length > 0"
                  class="hidden xl:flex items-center -space-x-2"
                >
                  <div
                    v-for="(source, index) in selectedSourcesData"
                    :key="source?.id"
                    class="w-8 h-8 rounded-full bg-elevated border-2 border-surface flex items-center justify-center shadow-lg hover:z-10 transition-all hover:scale-110"
                    :style="{ zIndex: selectedSourcesData.length - index }"
                    :title="source?.name"
                  >
                    <img
                      v-if="source?.iconType === 'image'"
                      :src="source.icon"
                      :alt="source.name"
                      class="w-4 h-4 object-contain"
                    />
                    <svg
                      v-else-if="source?.icon === 'hn'"
                      viewBox="0 0 24 24"
                      class="w-4 h-4 text-[#FF6600]"
                      fill="currentColor"
                    >
                      <path
                        d="M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"
                      />
                    </svg>
                  </div>
                </div>

                <!-- Mode Badge (Hidden on screens < 13 inch) -->
                <div
                  class="hidden xl:flex"
                  :class="
                    selectedMode === 'keyword' ? 'badge-mode-keyword' : 'badge-mode-conversation'
                  "
                >
                  <component
                    :is="searchModes.find((m) => m.id === selectedMode)?.icon"
                    :size="14"
                  />
                  <span>{{ currentModeName }}</span>
                </div>

                <!-- Subreddit Dropdown (Minimal) (Visible on all screens except mobile) -->
                <div
                  v-if="isRedditSelected"
                  class="hidden md:block relative dropdown-subreddit flex-shrink-0"
                >
                  <button
                    ref="subredditButtonRef"
                    @click.stop="toggleSubredditPopup"
                    class="flex items-center gap-2 px-3 py-1.5 hover:bg-elevated rounded-lg text-sm text-secondary hover:text-primary transition-all whitespace-nowrap"
                  >
                    <Hash :size="14" class="text-muted" />
                    <!-- Compact text for < 13 inch, full text for >= 13 inch -->
                    <span class="text-xs xl:hidden">{{ subredditButtonTextCompact }}</span>
                    <span class="text-xs hidden xl:inline">{{ subredditButtonText }}</span>
                    <ChevronDown :size="14" class="text-subtle" />
                  </button>

                  <!-- Subreddit Dropdown Menu - Anchored Below Button -->
                  <Teleport to="body">
                    <div
                      v-if="subredditOpen"
                      class="dropdown-subreddit fixed w-80 bg-elevated rounded-2xl shadow-2xl overflow-hidden z-100"
                      :style="{
                        top: `${subredditPopupPos.top}px`,
                        left: `${subredditPopupPos.left}px`,
                      }"
                    >
                      <!-- Search Input -->
                      <div class="p-3">
                        <input
                          v-model="subredditSearch"
                          type="text"
                          placeholder="Search subreddits..."
                          class="input-base text-sm focus-ring-brand"
                          @click.stop
                        />
                      </div>

                      <!-- Subreddit List -->
                      <div class="max-h-80 overflow-y-auto p-2 scrollbar-hide">
                        <button
                          @click.stop="toggleSubreddit('')"
                          class="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary text-secondary"
                        >
                          <Hash :size="16" class="shrink-0 text-tertiary" />
                          <span class="text-sm flex-1 font-medium">All Subreddits</span>
                          <div class="w-5 h-5 shrink-0 flex items-center justify-center">
                            <div
                              v-if="isSubredditSelected('')"
                              class="w-5 h-5 rounded-md bg-info flex items-center justify-center"
                            >
                              <Check :size="14" class="text-primary" />
                            </div>
                            <div v-else class="w-5 h-5 rounded-md border-2 border-strata-600" />
                          </div>
                        </button>
                        <button
                          v-for="subreddit in filteredSubreddits"
                          :key="subreddit"
                          @click.stop="toggleSubreddit(subreddit)"
                          class="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary text-secondary"
                        >
                          <Hash :size="16" class="shrink-0 text-tertiary" />
                          <span class="text-sm flex-1 font-medium">r/{{ subreddit }}</span>
                          <div class="w-5 h-5 shrink-0 flex items-center justify-center">
                            <div
                              v-if="isSubredditSelected(subreddit)"
                              class="w-5 h-5 rounded-md bg-info flex items-center justify-center"
                            >
                              <Check :size="14" class="text-primary" />
                            </div>
                            <div v-else class="w-5 h-5 rounded-md border-2 border-strata-600" />
                          </div>
                        </button>
                      </div>
                    </div>
                  </Teleport>
                </div>
              </div>

              <!-- Right: Search Button (Always visible) -->
              <div class="pt-2 md:pt-4">
                <button
                  @click="handleSearch"
                  :disabled="!canSearch"
                  class="flex items-center justify-center w-9 h-9 md:w-10 md:h-10 rounded-xl transition-all flex-shrink-0"
                  :class="
                    canSearch
                      ? 'bg-brand hover:bg-brand-bright text-base text-strata-900 cursor-pointer shadow-lg shadow-brand/20'
                      : 'bg-strata-700 text-subtle cursor-not-allowed'
                  "
                >
                  <ArrowUp :size="18" class="md:hidden stroke-[2.5]" />
                  <ArrowUp :size="20" class="hidden md:block stroke-[2.5]" />
                </button>
              </div>
            </div>
          </div>

          <!-- Helper Text (hide when results appear) -->
          <Transition
            enter-active-class="transition-all duration-400 ease-out"
            leave-active-class="transition-all duration-400 ease-out"
            enter-from-class="opacity-0"
            leave-to-class="opacity-0 scale-95"
          >
            <div v-if="searchResults.length === 0 && !hasSearched" class="mt-4 text-center">
              <p class="text-sm text-muted">
                <span v-if="selectedMode === 'keyword'">
                  Separate keywords with semicolons for better results
                </span>
                <span v-else>
                  Ask anything about user feedback, complaints, or feature requests
                </span>
              </p>
            </div>
          </Transition>

          <!-- Action Bar (Track, Sort, Filter) -->
          <Transition
            enter-active-class="transition-all duration-600 ease-out"
            leave-active-class="transition-all duration-300 ease-out"
            enter-from-class="opacity-0 -translate-y-4"
            leave-to-class="opacity-0 translate-y-2"
          >
            <div
              v-if="searchResults.length > 0"
              class="flex items-center justify-between gap-3 pt-6 pb-4 border-b border-subtle"
            >
              <!-- Left: Track Keywords -->
              <button
                @click="handleTrackKeywords"
                class="flex items-center gap-2 px-4 py-2 rounded-xl transition-all"
                :class="
                  isTracking
                    ? 'bg-elevated text-brand'
                    : 'hover:bg-elevated text-secondary hover:text-primary'
                "
              >
                <Bell v-if="!isTracking" :size="16" />
                <BellRing v-else :size="16" />
                <span class="text-sm font-medium">Track</span>
              </button>

              <!-- Right: Sort and Filter -->
              <div class="flex items-center gap-2">
                <!-- Sort Dropdown -->
                <div class="relative dropdown-sort">
                  <button
                    ref="sortButtonRef"
                    @click.stop="toggleSortDropdown"
                    class="flex items-center gap-2 px-4 py-2 rounded-xl hover:bg-elevated text-secondary hover:text-primary transition-all"
                  >
                    <svg
                      xmlns="http://www.w3.org/2000/svg"
                      width="16"
                      height="16"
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
                    <ChevronDown :size="14" />
                  </button>

                  <!-- Sort Dropdown Menu - Anchored Below Button -->
                  <Teleport to="body">
                    <div
                      v-if="sortDropdownOpen"
                      class="dropdown-sort fixed w-56 bg-elevated rounded-2xl shadow-2xl overflow-hidden z-100"
                      :style="{
                        top: `${sortPopupPos.top}px`,
                        left: `${sortPopupPos.left}px`,
                      }"
                    >
                      <div class="p-2 space-y-1">
                        <button
                          v-for="option in sortOptions"
                          :key="option"
                          @click.stop="selectSortOption(option)"
                          class="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary text-secondary"
                        >
                          <span class="text-sm flex-1 font-medium">{{ option }}</span>
                          <Check
                            v-if="currentSort === option"
                            :size="16"
                            class="text-info shrink-0"
                          />
                        </button>
                      </div>
                    </div>
                  </Teleport>
                </div>

                <!-- Canvas Button -->
                <button
                  @click="toggleFilterPanel"
                  class="flex items-center gap-2 px-4 py-2 rounded-xl bg-strata-800 hover:bg-strata-700 text-secondary hover:text-primary transition-all"
                >
                  <Layout :size="16" />
                  <span class="text-sm font-medium">Canvas</span>
                </button>
              </div>
            </div>
          </Transition>
        </div>
        <!-- End Sticky Container -->

        <!-- Search Results List -->
        <Transition
          enter-active-class="transition-all duration-700 ease-out"
          leave-active-class="transition-all duration-300 ease-out"
          enter-from-class="opacity-0 translate-y-8"
          leave-to-class="opacity-0 -translate-y-4"
        >
          <div v-if="searchResults.length > 0" class="mt-6 space-y-4">
            <SearchResultItem
              v-for="result in searchResults"
              :key="result.id"
              :result="result"
              :keywords="searchKeywords"
              @save="handleSaveResult"
            />
          </div>
        </Transition>

        <!-- Empty State -->
        <Transition
          enter-active-class="transition-all duration-500 ease-out"
          leave-active-class="transition-all duration-300 ease-out"
          enter-from-class="opacity-0 scale-95"
          leave-to-class="opacity-0 scale-95"
        >
          <div v-if="hasSearched && searchResults.length === 0" class="mt-20 text-center">
            <div
              class="w-16 h-16 mx-auto mb-4 rounded-full bg-elevated flex items-center justify-center"
            >
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="32"
                height="32"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                class="text-muted"
              >
                <circle cx="11" cy="11" r="8" />
                <path d="m21 21-4.35-4.35" />
              </svg>
            </div>
            <h3 class="text-xl font-medium text-primary mb-2">No results found</h3>
            <p class="text-tertiary">Try adjusting your search terms or filters</p>
          </div>
        </Transition>

        <!-- Initial State -->
        <Transition
          enter-active-class="transition-all duration-500 ease-out"
          leave-active-class="transition-all duration-300 ease-out"
          enter-from-class="opacity-0 scale-95"
          leave-to-class="opacity-0 scale-95"
        >
          <div v-if="!hasSearched && searchResults.length === 0" class="mt-20 text-center">
            <div
              class="w-16 h-16 mx-auto mb-4 rounded-full bg-elevated flex items-center justify-center"
            >
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="32"
                height="32"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                class="text-brand"
              >
                <circle cx="11" cy="11" r="8" />
                <path d="m21 21-4.35-4.35" />
              </svg>
            </div>
            <h3 class="text-xl font-medium text-primary mb-2">Start your search</h3>
            <p class="text-tertiary">Discover insights from across multiple platforms</p>
          </div>
        </Transition>
      </div>
      <!-- End Main Content -->

      <!-- Canvas Panel - Responsive -->
      <Teleport to="body">
        <!-- Desktop: Slide from right (≥ 1280px) -->
        <Transition
          enter-active-class="transition-all duration-500 ease-out"
          leave-active-class="transition-all duration-300 ease-out"
          enter-from-class="opacity-0 translate-x-8"
          leave-to-class="opacity-0 translate-x-8"
        >
          <div
            v-if="canvasOpen && windowWidth >= 1280"
            class="fixed top-0 right-0 h-screen transition-all duration-500 ease-out z-50 p-3"
            :style="{ width: `${canvasWidth}vw` }"
          >
            <div
              class="bg-strata-900 rounded-3xl shadow-2xl shadow-black/20 h-full flex flex-col border border-base"
            >
              <!-- Canvas Header -->
              <div
                class="border-b border-subtle px-6 py-4 flex items-center justify-between flex-shrink-0"
              >
                <div class="flex items-center gap-2">
                  <Layout :size="18" class="text-primary" />
                  <h2 class="text-lg font-medium text-primary">Canvas</h2>
                </div>
                <div class="flex items-center gap-2">
                  <button
                    @click="() => {}"
                    class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary"
                    aria-label="Save canvas"
                  >
                    <Bookmark :size="16" />
                  </button>
                  <button
                    @click="() => {}"
                    class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary"
                    aria-label="Share canvas"
                  >
                    <Share2 :size="16" />
                  </button>
                  <button
                    @click="closeCanvas"
                    class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary"
                    aria-label="Close canvas"
                  >
                    <X :size="18" />
                  </button>
                </div>
              </div>

              <!-- Canvas Content -->
              <div class="p-6 overflow-y-auto flex-1 scrollbar-hide">
                <div class="sticky top-0 bg-strata-900/90 backdrop-blur-md pb-5 z-10">
                  <div class="border-b border-strata-800/80 pb-2">
                    <div class="flex items-center justify-center gap-2 overflow-x-auto scrollbar-hide">
                    <button
                      v-for="tab in canvasTabs"
                      :key="tab.id"
                      @click="activeCanvasTab = tab.id"
                      class="relative px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all whitespace-nowrap"
                      :class="
                        activeCanvasTab === tab.id
                          ? 'bg-strata-700 text-primary'
                          : 'text-secondary hover:text-primary hover:bg-strata-800/70'
                      "
                    >
                      {{ tab.label }}
                      <span
                        v-if="activeCanvasTab === tab.id"
                        class="absolute -bottom-2 left-1/2 h-0.5 w-5 -translate-x-1/2 rounded-full bg-mint"
                      ></span>
                    </button>
                    </div>
                  </div>
                </div>

                <div class="pt-8">
                  <h1 class="text-2xl font-semibold text-primary">
                    {{ canvasTabs.find((tab) => tab.id === activeCanvasTab)?.label }}
                  </h1>
                </div>
              </div>
            </div>
          </div>
        </Transition>

        <!-- Mobile/Tablet: Full screen overlay (< 1280px) -->
        <Transition
          enter-active-class="transition-all duration-300 ease-out"
          leave-active-class="transition-all duration-300 ease-out"
          enter-from-class="opacity-0 translate-y-full"
          leave-to-class="opacity-0 translate-y-full"
        >
          <div
            v-if="canvasOpen && windowWidth < 1280"
            class="fixed inset-0 z-50 bg-strata-900 flex flex-col"
          >
            <!-- Canvas Header -->
            <div
              class="border-b border-subtle px-4 py-3 flex items-center justify-between flex-shrink-0 safe-top"
            >
              <div class="flex items-center gap-2">
                <Layout :size="16" class="text-primary" />
                <h2 class="text-base font-medium text-primary">Canvas</h2>
              </div>
              <div class="flex items-center gap-2">
                <button
                  @click="() => {}"
                  class="w-10 h-10 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary active:scale-95"
                  aria-label="Save canvas"
                >
                  <Bookmark :size="18" />
                </button>
                <button
                  @click="() => {}"
                  class="w-10 h-10 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary active:scale-95"
                  aria-label="Share canvas"
                >
                  <Share2 :size="18" />
                </button>
                <button
                  @click="closeCanvas"
                  class="w-10 h-10 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary active:scale-95"
                  aria-label="Close canvas"
                >
                  <X :size="20" />
                </button>
              </div>
            </div>

            <!-- Canvas Content -->
            <div class="p-4 overflow-y-auto flex-1 scrollbar-hide safe-bottom">
              <div class="sticky top-0 bg-strata-900/90 backdrop-blur-md pb-5 z-10">
                <div class="border-b border-strata-800/80 pb-2">
                  <div class="flex items-center justify-center gap-2 overflow-x-auto scrollbar-hide">
                  <button
                    v-for="tab in canvasTabs"
                    :key="tab.id"
                    @click="activeCanvasTab = tab.id"
                    class="relative px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all whitespace-nowrap"
                    :class="
                      activeCanvasTab === tab.id
                        ? 'bg-strata-700 text-primary'
                        : 'text-secondary hover:text-primary hover:bg-strata-800/70'
                    "
                  >
                    {{ tab.label }}
                    <span
                      v-if="activeCanvasTab === tab.id"
                      class="absolute -bottom-2 left-1/2 h-0.5 w-5 -translate-x-1/2 rounded-full bg-mint"
                    ></span>
                  </button>
                  </div>
                </div>
              </div>

              <div class="pt-6">
                <h1 class="text-xl font-semibold text-primary">
                  {{ canvasTabs.find((tab) => tab.id === activeCanvasTab)?.label }}
                </h1>
              </div>
            </div>
          </div>
        </Transition>
      </Teleport>
    </AppLayout>
  </div>
</template>
