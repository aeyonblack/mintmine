<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import AppLayout from '@/layouts/AppLayout.vue'
import {
  ChevronRight,
  ChevronDown,
  Check,
  ArrowUp,
  Feather,
  Hash,
  Plus,
  ChevronRight as ChevronRightIcon,
} from 'lucide-vue-next'
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import AppStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import GooglePlayIcon from '@/assets/google-play-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'

/**
 * MintMine Search - Claude Inspired Design
 * Premium search interface with nested menus and stacked source icons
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

// Refs for buttons
const sourcesButtonRef = ref<HTMLElement | null>(null)
const subredditButtonRef = ref<HTMLElement | null>(null)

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

// Computed
const isRedditSelected = computed(() => selectedSources.value.includes('reddit'))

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

  // TODO: Implement actual search logic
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
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<template>
  <AppLayout>
    <!-- Breadcrumbs -->
    <template #breadcrumbs>
      <div class="flex items-center gap-1.5 text-sm">
        <span class="text-slate-400">Home</span>
        <ChevronRight :size="14" class="text-slate-600" />
        <span class="text-white font-medium">Search</span>
      </div>
    </template>

    <!-- Page Header -->
    <template #page-header>
      <div class="mb-8">
        <h1 class="text-3xl font-medium text-white mb-2">Search</h1>
        <p class="text-slate-400">Discover insights across platforms</p>
      </div>
    </template>

    <!-- Main Content -->
    <div class="max-w-5xl mx-auto">
      <!-- Search Container - Claude Inspired -->
      <div class="relative">
        <!-- Main Input Card -->
        <div
          class="bg-strata-900 rounded-3xl border border-strata-700 shadow-2xl shadow-black/20 overflow-visible relative"
        >
          <!-- Input Area -->
          <div class="relative">
            <!-- Keyword Mode: Chips + Input -->
            <div
              v-if="selectedMode === 'keyword'"
              class="px-4 pt-4 pb-2 min-h-[60px] flex flex-wrap items-center gap-2"
            >
              <!-- Keyword Chips -->
              <div
                v-for="(keyword, index) in keywords"
                :key="index"
                class="inline-flex items-center gap-1.5 px-3 py-1.5 bg-blue-500/20 text-blue-300 rounded-lg text-sm font-medium border border-blue-500/30 animate-in fade-in slide-in-from-left-2 duration-200"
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
                :placeholder="keywords.length === 0 ? currentPlaceholder : 'Add another keyword...'"
                @keydown="handleKeywordInput"
                @keydown.enter.exact.prevent="handleSearch"
                class="flex-1 min-w-[200px] bg-transparent text-white text-lg placeholder:text-slate-500 focus:outline-none"
              />
            </div>

            <!-- Conversation Mode: Textarea -->
            <textarea
              v-else
              v-model="searchQuery"
              :placeholder="currentPlaceholder"
              @keydown.enter.exact.prevent="handleSearch"
              rows="1"
              class="w-full bg-transparent px-4 pt-4 pb-2 text-white text-lg placeholder:text-slate-500 resize-none focus:outline-none"
              style="field-sizing: content; max-height: 200px"
            />
          </div>

          <!-- Bottom Bar with Controls -->
          <div class="px-3 pb-2 flex items-center justify-between gap-2 border-strata-800">
            <!-- Left: Add Button, Source Icons, Mode Badge, and Controls -->
            <div class="flex items-center gap-3">
              <!-- Add Sources Button (Leftmost) - Click to Open -->
              <div class="relative dropdown-sources">
                <button
                  ref="sourcesButtonRef"
                  @click.stop="toggleSourcesPopup"
                  class="w-8 h-8 rounded-full bg-strata-800 hover:bg-strata-700 flex items-center justify-center transition-all border border-strata-700 hover:border-strata-600"
                >
                  <Plus :size="16" class="text-slate-400" />
                </button>

                <!-- Sources Dropdown Menu - Anchored Below Button -->
                <Teleport to="body">
                  <div
                    v-if="sourcesOpen"
                    class="dropdown-sources fixed bg-strata-800 border border-strata-700 rounded-2xl shadow-2xl overflow-visible z-[100]"
                    style="min-width: 280px"
                    :style="{
                      top: `${sourcesPopupPos.top}px`,
                      left: `${sourcesPopupPos.left}px`,
                    }"
                  >
                    <div class="p-2">
                      <!-- Mode Selection with Click -->
                      <div class="relative">
                        <button
                          @click="toggleModePopup"
                          class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-left transition-all hover:bg-strata-700 text-slate-300"
                        >
                          <Feather :size="18" class="shrink-0 text-slate-400" />
                          <span class="text-sm flex-1 font-medium">Mode</span>
                          <ChevronRightIcon :size="16" class="text-slate-500 shrink-0" />
                        </button>

                        <!-- Nested Mode Menu -->
                        <div
                          v-if="modePopupOpen"
                          class="absolute left-full top-0 ml-2 min-w-[320px] bg-strata-800 border border-strata-700 rounded-2xl shadow-2xl overflow-hidden z-[110]"
                        >
                          <div class="p-2">
                            <button
                              v-for="mode in searchModes"
                              :key="mode.id"
                              @click="selectMode(mode.id)"
                              class="w-full flex items-start gap-3 px-4 py-3 rounded-xl text-left transition-all hover:bg-strata-700"
                              :class="
                                selectedMode === mode.id
                                  ? 'text-white bg-strata-700/50'
                                  : 'text-slate-300'
                              "
                            >
                              <component
                                :is="mode.icon"
                                :size="18"
                                class="shrink-0 mt-0.5"
                                :class="
                                  selectedMode === mode.id ? 'text-blue-400' : 'text-slate-400'
                                "
                              />
                              <div class="flex-1">
                                <div class="text-sm font-medium">{{ mode.name }}</div>
                                <div class="text-xs text-slate-500 mt-0.5">
                                  {{ mode.description }}
                                </div>
                              </div>
                              <Check
                                v-if="selectedMode === mode.id"
                                :size="18"
                                class="text-blue-400 shrink-0 mt-0.5"
                              />
                            </button>
                          </div>
                        </div>
                      </div>

                      <!-- Divider -->
                      <div class="h-px bg-strata-700 my-2"></div>

                      <!-- Sources List -->
                      <button
                        v-for="source in availableSources"
                        :key="source.id"
                        @click.stop="toggleSource(source.id)"
                        class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-left transition-all hover:bg-strata-700 text-slate-300"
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
                            class="w-5 h-5 rounded-md bg-blue-500 flex items-center justify-center"
                          >
                            <Check :size="14" class="text-white" />
                          </div>
                          <div v-else class="w-5 h-5 rounded-md border-2 border-strata-600" />
                        </div>
                      </button>
                    </div>
                  </div>
                </Teleport>
              </div>

              <!-- Selected Source Icons - Stacked -->
              <div v-if="selectedSourcesData.length > 0" class="flex items-center -space-x-2">
                <div
                  v-for="(source, index) in selectedSourcesData"
                  :key="source?.id"
                  class="w-8 h-8 rounded-full bg-strata-800 border-2 border-strata-900 flex items-center justify-center shadow-lg hover:z-10 transition-all hover:scale-110"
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

              <!-- Mode Badge -->
              <div
                class="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5"
                :class="
                  selectedMode === 'keyword'
                    ? 'bg-violet-500/20 text-violet-300'
                    : 'bg-blue-500/20 text-blue-300'
                "
              >
                <component :is="searchModes.find((m) => m.id === selectedMode)?.icon" :size="14" />
                <span>{{ currentModeName }}</span>
              </div>

              <!-- Subreddit Dropdown (Minimal) -->
              <div v-if="isRedditSelected" class="relative dropdown-subreddit">
                <button
                  ref="subredditButtonRef"
                  @click.stop="toggleSubredditPopup"
                  class="flex items-center gap-2 px-3 py-1.5 hover:bg-strata-800 rounded-lg text-sm text-slate-300 hover:text-white transition-all"
                >
                  <Hash :size="14" class="text-slate-500" />
                  <span class="text-xs">{{ subredditButtonText }}</span>
                  <ChevronDown :size="14" class="text-slate-600" />
                </button>

                <!-- Subreddit Dropdown Menu - Anchored Below Button -->
                <Teleport to="body">
                  <div
                    v-if="subredditOpen"
                    class="dropdown-subreddit fixed w-80 bg-strata-800 rounded-2xl shadow-2xl overflow-hidden z-[100]"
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
                        class="w-full bg-strata-900 rounded-lg px-4 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
                        @click.stop
                      />
                    </div>

                    <!-- Subreddit List -->
                    <div class="max-h-80 overflow-y-auto p-2">
                      <button
                        @click.stop="toggleSubreddit('')"
                        class="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl text-left transition-all hover:bg-strata-700 text-slate-300"
                      >
                        <Hash :size="16" class="shrink-0 text-slate-400" />
                        <span class="text-sm flex-1 font-medium">All Subreddits</span>
                        <div class="w-5 h-5 shrink-0 flex items-center justify-center">
                          <div
                            v-if="isSubredditSelected('')"
                            class="w-5 h-5 rounded-md bg-blue-500 flex items-center justify-center"
                          >
                            <Check :size="14" class="text-white" />
                          </div>
                          <div v-else class="w-5 h-5 rounded-md border-2 border-strata-600" />
                        </div>
                      </button>
                      <button
                        v-for="subreddit in filteredSubreddits"
                        :key="subreddit"
                        @click.stop="toggleSubreddit(subreddit)"
                        class="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl text-left transition-all hover:bg-strata-700 text-slate-300"
                      >
                        <Hash :size="16" class="shrink-0 text-slate-400" />
                        <span class="text-sm flex-1 font-medium">r/{{ subreddit }}</span>
                        <div class="w-5 h-5 shrink-0 flex items-center justify-center">
                          <div
                            v-if="isSubredditSelected(subreddit)"
                            class="w-5 h-5 rounded-md bg-blue-500 flex items-center justify-center"
                          >
                            <Check :size="14" class="text-white" />
                          </div>
                          <div v-else class="w-5 h-5 rounded-md border-2 border-strata-600" />
                        </div>
                      </button>
                    </div>
                  </div>
                </Teleport>
              </div>
            </div>

            <!-- Right: Search Button -->
            <div class="pt-4">
              <button
                @click="handleSearch"
                :disabled="!canSearch"
                class="flex items-center justify-center w-10 h-10 rounded-xl transition-all"
                :class="
                  canSearch
                    ? 'bg-mint hover:bg-mint-glow text-strata-900 cursor-pointer shadow-lg shadow-mint/20'
                    : 'bg-strata-800 text-slate-600 cursor-not-allowed'
                "
              >
                <ArrowUp :size="20" class="stroke-[2.5]" />
              </button>
            </div>
          </div>
        </div>

        <!-- Helper Text -->
        <div class="mt-4 text-center">
          <p class="text-sm text-slate-500">
            <span v-if="selectedMode === 'keyword'">
              Separate keywords with semicolons for better results
            </span>
            <span v-else> Ask anything about user feedback, complaints, or feature requests </span>
          </p>
        </div>
      </div>
    </div>
  </AppLayout>
</template>
