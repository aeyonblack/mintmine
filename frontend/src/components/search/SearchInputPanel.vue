<script setup lang="ts">
import { computed, onMounted, onBeforeUnmount, ref, watch } from 'vue'
import {
  Check,
  ArrowUp,
  Feather,
  Hash,
  Network,
  Plus,
  Star,
  ChevronRight as ChevronRightIcon,
  ChevronDown,
  SlidersHorizontal,
  Rocket,
  Layers,
  Search,
} from 'lucide-vue-next'
import type { TimeRange, SearchReach } from '@/types/search'
import { normalizeSubredditKey } from '@/services/subreddits'
import { MAX_FAVORITE_SUBREDDITS, useSubredditFavoritesStore } from '@/stores/subredditFavorites'
import {
  canSelectSubreddit,
  MAX_SELECTED_SUBREDDITS,
  normalizeSelectedSubreddits,
  toggleSubredditSelection,
} from '@/features/reddit-map/selection'

interface SearchMode {
  id: string
  name: string
  description: string
  icon: typeof Feather
}

interface SourceOption {
  id: string
  name: string
  icon: string
  iconType: 'image' | 'svg'
}

const props = defineProps<{
  availableSources: SourceOption[]
  searchModes: SearchMode[]
  subredditOptions: string[]
  hasSearched: boolean
  resultsCount: number
  modePlaceholder?: string
  allowedSources?: string[]
  depthValues?: { quick: number; standard: number; deep: number }
  availableTimeRanges?: TimeRange[]
  availableReaches?: SearchReach[]
  showProUpgradeHints?: boolean
  proUpgradePath?: string | null
}>()

const emit = defineEmits<{
  (e: 'search'): void
  (e: 'openSubredditMap'): void
}>()

const searchQuery = defineModel<string>('searchQuery', { required: true })
const keywords = defineModel<string[]>('keywords', { required: true })
const currentKeyword = defineModel<string>('currentKeyword', { required: true })
const selectedMode = defineModel<string>('selectedMode', { required: true })
const selectedSources = defineModel<string[]>('selectedSources', { required: true })
const selectedSubreddits = defineModel<string[]>('selectedSubreddits', { required: true })
const subredditSearch = defineModel<string>('subredditSearch', { required: true })
const selectedTimeRange = defineModel<TimeRange>('selectedTimeRange', { required: true })
const selectedReach = defineModel<SearchReach>('selectedReach', { required: true })

const sourcesOpen = ref(false)
const modePopupOpen = ref(false)
const subredditOpen = ref(false)
const filtersOpen = ref(false)

const sourcesPopupPos = ref({ top: 0, left: 0, maxHeight: 500 })
const subredditPopupPos = ref({ top: 0, left: 0, maxHeight: 400 })
const modePopupPos = ref({ top: 0, left: 0, maxHeight: 400 })
const filtersPopupPos = ref({ top: 0, left: 0, maxHeight: 450 })

const sourcesButtonRef = ref<HTMLElement | null>(null)
const subredditButtonRef = ref<HTMLElement | null>(null)
const modeButtonRef = ref<HTMLElement | null>(null)
const filtersButtonRef = ref<HTMLElement | null>(null)
const favoritesMenuItemRef = ref<HTMLElement | null>(null)
const subredditFavoritesStore = useSubredditFavoritesStore()

const favoritesSubmenuOpen = ref(false)
const favoritesSubmenuPos = ref({ top: 0, left: 0, maxHeight: 320 })
let favoritesSubmenuCloseTimer: number | null = null

// Time range options
const timeRangeOptions: { id: TimeRange; label: string; short: string }[] = [
  { id: 'day', label: 'Past Day', short: '24h' },
  { id: 'week', label: 'Past Week', short: '1w' },
  { id: 'month', label: 'Past Month', short: '1m' },
  { id: '3months', label: 'Past 3 Months', short: '3m' },
  { id: '6months', label: 'Past 6 Months', short: '6m' },
  { id: 'year', label: 'Past Year', short: '1y' },
  { id: 'all', label: 'All Time', short: 'All' },
]

// Reach (result depth) options with descriptions
const reachOptions = computed(() => {
  const depths = props.depthValues || { quick: 50, standard: 100, deep: 500 }
  return [
    {
      id: 'quick',
      name: 'Quick',
      description: 'Focused scan of the strongest matches',
      count: `~${depths.quick}`,
      icon: Rocket,
    },
    {
      id: 'standard',
      name: 'Standard',
      description: 'Balanced depth across the selected window',
      count: `~${depths.standard}`,
      icon: Layers,
    },
    {
      id: 'deep',
      name: 'Deep',
      description: 'The widest semantic sweep',
      count: `~${depths.deep}`,
      icon: Search,
    },
  ] as { id: SearchReach; name: string; description: string; count: string; icon: typeof Rocket }[]
})

const isReachAvailable = (reach: SearchReach) => {
  if (!props.availableReaches || props.availableReaches.length === 0) return true
  return props.availableReaches.includes(reach)
}

const isTimeRangeAvailable = (range: TimeRange) => {
  if (!props.availableTimeRanges || props.availableTimeRanges.length === 0) return true
  return props.availableTimeRanges.includes(range)
}

// Combined compact label for button display
const filtersLabelCompact = computed(() => {
  const timeLabels: Record<TimeRange, string> = {
    day: '24h',
    week: '1w',
    month: '1m',
    '3months': '3m',
    '6months': '6m',
    year: '1y',
    all: 'All',
  }
  const reachLabels: Record<SearchReach, string> = {
    quick: 'Quick',
    standard: 'Std',
    deep: 'Deep',
  }
  return `${timeLabels[selectedTimeRange.value]} · ${reachLabels[selectedReach.value]}`
})

const hasLockedTimeRanges = computed(() =>
  timeRangeOptions.some((option) => !isTimeRangeAvailable(option.id)),
)

const hasLockedReaches = computed(() =>
  reachOptions.value.some((option) => !isReachAvailable(option.id)),
)

const isRedditSelected = computed(() => selectedSources.value.includes('reddit'))

const currentPlaceholder = computed(() => {
  if (props.modePlaceholder) {
    return props.modePlaceholder
  }
  if (selectedMode.value === 'keyword') {
    return 'Enter keywords separated by semicolons (e.g. project management; productivity)'
  }
  return 'How can I help you today?'
})

const currentModeName = computed(() => {
  const mode = props.searchModes.find((m) => m.id === selectedMode.value)
  return mode?.name || 'Mode'
})

// Check if a source is allowed in the current mode
const isSourceAllowed = (sourceId: string) => {
  if (!props.allowedSources || props.allowedSources.length === 0) return true
  return props.allowedSources.includes(sourceId)
}

const favoriteSubreddits = computed(() => subredditFavoritesStore.favorites)
const selectedSubredditRows = computed(() => normalizeSelectedSubreddits(selectedSubreddits.value))
const hasRequiredSubredditScope = computed(
  () => !isRedditSelected.value || selectedSubreddits.value.length > 0,
)
const subredditPopupTargetHeight = computed(() => {
  const baseHeight = 142
  const selectedSectionHeight = 40 + Math.max(selectedSubredditRows.value.length, 1) * 42
  const total = baseHeight + selectedSectionHeight
  return Math.min(Math.max(total, 280), 520)
})
const favoritesSubmenuTargetHeight = computed(() => {
  const total = 72 + Math.max(favoriteSubreddits.value.length, 2) * 44
  return Math.min(Math.max(total, 180), 560)
})

const selectedSourcesData = computed(() => {
  return selectedSources.value
    .map((id) => props.availableSources.find((source) => source.id === id))
    .filter(Boolean)
})

const subredditButtonText = computed(() => {
  if (selectedSubreddits.value.length === 0) {
    return 'Pick Subreddits'
  }
  if (selectedSubreddits.value.length === 1) {
    return `r/${selectedSubreddits.value[0]}`
  }
  return `${selectedSubreddits.value.length} Subreddits`
})

const subredditButtonTextCompact = computed(() => {
  if (selectedSubreddits.value.length === 0) {
    return 'Pick'
  }
  return `${selectedSubreddits.value.length}`
})

const canSearch = computed(() => {
  if (!hasRequiredSubredditScope.value) {
    return false
  }
  if (selectedMode.value === 'keyword') {
    return keywords.value.length > 0 || currentKeyword.value.trim().length > 0
  }
  return searchQuery.value.trim().length > 0
})

const toggleSource = (sourceId: string) => {
  // Don't allow toggling disabled sources
  if (!isSourceAllowed(sourceId)) return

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

  if (modeId === 'keyword') {
    searchQuery.value = ''
  } else {
    keywords.value = []
    currentKeyword.value = ''
  }
}

const toggleSubreddit = (subreddit: string) => {
  if (subreddit === '') {
    selectedSubreddits.value = []
    subredditSearch.value = ''
    return
  }

  if (!canToggleSubredditSelection(subreddit)) {
    return
  }

  selectedSubreddits.value = toggleSubredditSelection(selectedSubreddits.value, subreddit)
}

const isSubredditSelected = (subreddit: string) => {
  if (subreddit === '') {
    return selectedSubreddits.value.length === 0
  }
  const subredditKey = normalizeSubredditKey(subreddit)
  return selectedSubreddits.value.some(
    (selected) => normalizeSubredditKey(selected) === subredditKey,
  )
}

const handleOpenSubredditMap = () => {
  closeFavoritesSubmenu()
  subredditOpen.value = false
  emit('openSubredditMap')
}

const toggleFavoriteSubreddit = (subreddit: string) => {
  if (!canToggleFavoriteSubreddit(subreddit)) return
  subredditFavoritesStore.toggleFavorite(subreddit)
}

const canToggleSubredditSelection = (subreddit: string) =>
  canSelectSubreddit(selectedSubreddits.value, subreddit)

const canToggleFavoriteSubreddit = (subreddit: string) =>
  subredditFavoritesStore.canAddFavorite(subreddit)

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
  emit('search')
}

const toggleSourcesPopup = () => {
  if (!sourcesButtonRef.value) return

  if (!sourcesOpen.value) {
    const rect = sourcesButtonRef.value.getBoundingClientRect()
    const top = rect.bottom + 10
    const availableHeight = window.innerHeight - top - 20 // 20px safety margin
    sourcesPopupPos.value = {
      top,
      left: rect.left,
      maxHeight: Math.min(availableHeight, 500), // cap at 500px max
    }
  }

  sourcesOpen.value = !sourcesOpen.value
  modePopupOpen.value = false
}

const toggleModePopup = (event: Event) => {
  event.stopPropagation()

  if (!modePopupOpen.value && modeButtonRef.value) {
    const rect = modeButtonRef.value.getBoundingClientRect()
    const viewportWidth = window.innerWidth
    const popupWidth = 320

    // Position to the right of the button, or left if not enough space
    let left = rect.right + 8
    if (left + popupWidth > viewportWidth - 20) {
      left = rect.left - popupWidth - 8
    }

    const availableHeight = window.innerHeight - rect.top - 20
    modePopupPos.value = {
      top: rect.top,
      left: Math.max(20, left),
      maxHeight: Math.min(availableHeight, 400),
    }
  }

  modePopupOpen.value = !modePopupOpen.value
}

const toggleSubredditPopup = () => {
  if (!subredditButtonRef.value) return

  if (!subredditOpen.value) {
    const rect = subredditButtonRef.value.getBoundingClientRect()
    const top = rect.bottom + 10
    const availableHeight = window.innerHeight - top - 20 // 20px safety margin
    const popupWidth = Math.min(304, window.innerWidth - 32)
    const maxLeft = Math.max(16, window.innerWidth - popupWidth - 16)
    subredditPopupPos.value = {
      top,
      left: Math.min(Math.max(16, rect.left), maxLeft),
      maxHeight: availableHeight,
    }
  }

  if (subredditOpen.value) {
    closeFavoritesSubmenu()
  }
  subredditOpen.value = !subredditOpen.value
}

const updateFavoritesSubmenuPosition = () => {
  if (!favoritesMenuItemRef.value) return

  const rect = favoritesMenuItemRef.value.getBoundingClientRect()
  const popupWidth = Math.min(272, window.innerWidth - 32)
  const availableHeight = window.innerHeight - rect.top - 20

  let left = rect.right + 8
  if (left + popupWidth > window.innerWidth - 16) {
    left = rect.left - popupWidth - 8
  }

  favoritesSubmenuPos.value = {
    top: rect.top,
    left: Math.max(16, left),
    maxHeight: availableHeight,
  }
}

const clearFavoritesSubmenuCloseTimer = () => {
  if (favoritesSubmenuCloseTimer !== null) {
    window.clearTimeout(favoritesSubmenuCloseTimer)
    favoritesSubmenuCloseTimer = null
  }
}

const openFavoritesSubmenu = () => {
  if (!subredditOpen.value) return
  clearFavoritesSubmenuCloseTimer()
  updateFavoritesSubmenuPosition()
  favoritesSubmenuOpen.value = true
}

const scheduleFavoritesSubmenuClose = () => {
  clearFavoritesSubmenuCloseTimer()
  favoritesSubmenuCloseTimer = window.setTimeout(() => {
    favoritesSubmenuOpen.value = false
  }, 120)
}

const closeFavoritesSubmenu = () => {
  clearFavoritesSubmenuCloseTimer()
  favoritesSubmenuOpen.value = false
}

const toggleFiltersPopup = () => {
  if (!filtersButtonRef.value) return

  if (!filtersOpen.value) {
    const rect = filtersButtonRef.value.getBoundingClientRect()
    const top = rect.bottom + 8
    const availableHeight = window.innerHeight - top - 20
    // Wider popup - position from right edge
    const popupWidth = 540
    const viewportWidth = window.innerWidth
    // Position aligned to right edge of button, but don't overflow left
    let left = rect.right - popupWidth
    if (left < 16) left = 16
    // Also don't overflow right edge
    if (left + popupWidth > viewportWidth - 16) {
      left = viewportWidth - popupWidth - 16
    }

    filtersPopupPos.value = {
      top,
      left,
      maxHeight: Math.min(availableHeight, 400),
    }
  }

  filtersOpen.value = !filtersOpen.value
}

const selectTimeRange = (range: TimeRange) => {
  if (!isTimeRangeAvailable(range)) return
  selectedTimeRange.value = range
}

const selectReach = (reach: SearchReach) => {
  if (!isReachAvailable(reach)) return
  selectedReach.value = reach
}

const handleClickOutside = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (!target.closest('.dropdown-sources') && !target.closest('.dropdown-mode')) {
    sourcesOpen.value = false
    modePopupOpen.value = false
  }
  if (!target.closest('.dropdown-subreddit')) {
    subredditOpen.value = false
    closeFavoritesSubmenu()
  }
  if (!target.closest('.dropdown-filters')) {
    filtersOpen.value = false
  }
}

const syncSelectedSubreddits = () => {
  const normalized = normalizeSelectedSubreddits(selectedSubreddits.value)
  const hasSameValues =
    normalized.length === selectedSubreddits.value.length &&
    normalized.every(
      (value, index) => value === normalizeSubredditKey(selectedSubreddits.value[index]),
    )

  if (!hasSameValues) {
    selectedSubreddits.value = normalized
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
  clearFavoritesSubmenuCloseTimer()
})

watch(selectedSubreddits, syncSelectedSubreddits, { deep: true, immediate: true })
</script>

<template>
  <div class="shrink-0 bg-base pt-2 md:pt-4">
    <!-- Main Input Card -->
    <div
      class="bg-strata-900 rounded-2xl md:rounded-3xl border border-base shadow-[0_22px_44px_-34px_rgba(0,0,0,0.5)] overflow-visible relative"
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
              class="rounded p-0.5 text-secondary transition-colors hover:bg-surface-hover hover:text-primary"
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

          <!-- Keyword Input -->
          <input
            v-model="currentKeyword"
            type="text"
            class="input-inline w-full flex-1"
            :placeholder="keywords.length === 0 ? 'Type keyword and press ;' : ''"
            @keydown="handleKeywordInput"
            @keydown.enter.exact.prevent="handleSearch"
          />
        </div>

        <!-- Conversation Mode: Textarea -->
        <div v-else class="px-3 md:px-4 pt-3 md:pt-4 pb-2 min-h-[60px] flex items-center">
          <textarea
            v-model="searchQuery"
            class="input-textarea resize-none w-full"
            :placeholder="currentPlaceholder"
            rows="1"
            @keydown.enter.exact.prevent="handleSearch"
          ></textarea>
        </div>
      </div>

      <!-- Actions Row -->
      <div class="px-2 md:px-4 pb-3 md:pb-4">
        <div class="flex items-center justify-between">
          <!-- Left: Sources + Modes + Subreddits -->
          <div
            class="flex items-center gap-1 md:gap-1 overflow-x-auto scrollbar-hide flex-1 min-w-0"
          >
            <!-- Sources Dropdown -->
            <div class="relative dropdown-sources flex-shrink-0">
              <button
                ref="sourcesButtonRef"
                @click.stop="toggleSourcesPopup"
                class="w-9 h-9 rounded-full bg-strata-900/80 hover:bg-strata-950 flex items-center justify-center text-secondary hover:text-primary transition-all"
                aria-label="Sources"
              >
                <Plus :size="16" />
              </button>

              <!-- Sources Popup -->
              <Teleport to="body">
                <div
                  v-if="sourcesOpen"
                  class="dropdown-sources fixed bg-elevated border border-strata-700 rounded-2xl shadow-[0_24px_52px_-36px_rgba(0,0,0,0.62)] overflow-hidden z-100 w-[260px] flex flex-col"
                  :style="{
                    top: `${sourcesPopupPos.top}px`,
                    left: `${sourcesPopupPos.left}px`,
                    maxHeight: `${sourcesPopupPos.maxHeight}px`,
                  }"
                >
                  <div class="p-2 space-y-1 flex-1 min-h-0 overflow-y-auto scrollbar-hide">
                    <!-- Mode Selector -->
                    <div class="relative">
                      <button
                        ref="modeButtonRef"
                        @click.stop="toggleModePopup"
                        class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-left transition-all hover:bg-strata-750 hover:text-primary text-secondary"
                      >
                        <div class="flex-1 min-w-0">
                          <div class="text-sm font-medium">Mode</div>
                          <div class="text-xs text-muted mt-0.5">Search mode</div>
                        </div>
                        <ChevronRightIcon :size="16" class="text-muted shrink-0" />
                      </button>
                    </div>

                    <!-- Divider -->
                    <div class="divider-horizontal"></div>

                    <!-- Sources List -->
                    <button
                      v-for="source in availableSources"
                      :key="source.id"
                      @click.stop="toggleSource(source.id)"
                      class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-left transition-all"
                      :class="[
                        isSourceAllowed(source.id)
                          ? 'hover:bg-strata-750 hover:text-primary text-secondary cursor-pointer'
                          : 'opacity-40 cursor-not-allowed text-muted',
                      ]"
                    >
                      <!-- Source Icon with grayscale for disallowed sources -->
                      <div class="w-5 h-5 shrink-0 flex items-center justify-center">
                        <img
                          v-if="source.iconType === 'image'"
                          :src="source.icon"
                          :alt="source.name"
                          class="w-5 h-5 object-contain transition-all duration-200"
                          :class="{ grayscale: !isSourceAllowed(source.id) }"
                        />
                        <svg
                          v-else-if="source.icon === 'hn'"
                          viewBox="0 0 24 24"
                          class="w-5 h-5 transition-all duration-200"
                          :class="
                            !isSourceAllowed(source.id)
                              ? 'text-gray-500 grayscale'
                              : 'text-[#FF6600]'
                          "
                          fill="currentColor"
                        >
                          <path
                            d="M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"
                          />
                        </svg>
                      </div>

                      <!-- Source Name -->
                      <span class="flex-1 text-sm font-medium">{{ source.name }}</span>

                      <!-- Checkbox (show for allowed sources only) -->
                      <div
                        v-if="isSourceAllowed(source.id)"
                        class="w-5 h-5 shrink-0 flex items-center justify-center"
                      >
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

              <!-- Mode Popup (Teleported) -->
              <Teleport to="body">
                <div
                  v-if="modePopupOpen"
                  class="dropdown-mode fixed w-[260px] bg-elevated border border-strata-700 rounded-2xl shadow-[0_24px_52px_-36px_rgba(0,0,0,0.62)] overflow-hidden z-[110]"
                  :style="{
                    top: `${modePopupPos.top}px`,
                    left: `${modePopupPos.left}px`,
                    maxHeight: `${modePopupPos.maxHeight}px`,
                  }"
                >
                  <div class="p-2">
                    <!-- <div class="px-3 py-2 text-xs font-semibold uppercase text-muted">Search Mode</div> -->
                    <div class="space-y-1">
                      <button
                        v-for="mode in searchModes"
                        :key="mode.id"
                        @click.stop="selectMode(mode.id)"
                        class="w-full flex items-start gap-3 px-4 py-3 rounded-xl text-left transition-all hover:bg-strata-750 hover:text-primary"
                        :class="
                          selectedMode === mode.id
                            ? 'bg-strata-700/80 text-primary'
                            : 'text-secondary'
                        "
                      >
                        <component :is="mode.icon" :size="18" class="text-info shrink-0 mt-0.5" />
                        <div class="flex-1">
                          <div class="text-sm font-medium">{{ mode.name }}</div>
                          <div class="text-xs text-muted mt-0.5">{{ mode.description }}</div>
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
                class="w-8 h-8 rounded-full bg-elevated border-2 border-surface flex items-center justify-center shadow-[0_12px_22px_-18px_rgba(0,0,0,0.48)] hover:z-10 transition-all hover:scale-110"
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
              :class="selectedMode === 'keyword' ? 'badge-mode-keyword' : 'badge-mode-conversation'"
            >
              <component :is="searchModes.find((m) => m.id === selectedMode)?.icon" :size="14" />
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
                <span class="text-xs xl:hidden">{{ subredditButtonTextCompact }}</span>
                <span class="text-xs hidden xl:inline">{{ subredditButtonText }}</span>
                <ChevronDown :size="14" class="text-subtle" />
              </button>

              <!-- Subreddit Dropdown Menu - Anchored Below Button -->
              <Teleport to="body">
                <div
                  v-if="subredditOpen"
                  class="dropdown-subreddit fixed w-[304px] max-w-[calc(100vw-2rem)] bg-elevated border border-strata-700 rounded-[24px] shadow-[0_24px_52px_-36px_rgba(0,0,0,0.62)] overflow-hidden z-100 flex flex-col"
                  :style="{
                    top: `${subredditPopupPos.top}px`,
                    left: `${subredditPopupPos.left}px`,
                    minHeight: `${Math.min(subredditPopupPos.maxHeight, 360)}px`,
                    maxHeight: `${Math.min(subredditPopupPos.maxHeight, subredditPopupTargetHeight)}px`,
                  }"
                >
                  <div class="px-2 pt-2 pb">
                    <button
                      type="button"
                      @click.stop="handleOpenSubredditMap"
                      class="group flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-secondary transition-all hover:bg-strata-750 hover:text-primary"
                    >
                      <div
                        class="flex h-5 w-5 shrink-0 items-center justify-center transition-colors"
                      >
                        <Network :size="16" />
                      </div>
                      <span class="min-w-0 flex-1 text-md font-medium leading-none">Open Map</span>
                      <ChevronRightIcon
                        :size="15"
                        class="shrink-0 text-muted transition-all group-hover:translate-x-0.5"
                      />
                    </button>
                  </div>

                  <div class="px-2 pb-2">
                    <button
                      ref="favoritesMenuItemRef"
                      type="button"
                      class="group flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-secondary transition-all hover:bg-strata-750 hover:text-primary"
                      @mouseenter="openFavoritesSubmenu"
                      @mouseleave="scheduleFavoritesSubmenuClose"
                      @focusin="openFavoritesSubmenu"
                      @focusout="scheduleFavoritesSubmenuClose"
                      @click.stop="openFavoritesSubmenu"
                    >
                      <div class="flex h-5 w-5 shrink-0 items-center justify-center">
                        <Star :size="15" class="fill-current" />
                      </div>
                      <span class="min-w-0 flex-1 text-md font-medium leading-none">Favorites</span>
                      <span class="text-[11px] text-muted">
                        {{ favoriteSubreddits.length }}/{{ MAX_FAVORITE_SUBREDDITS }}
                      </span>
                      <ChevronRightIcon
                        :size="15"
                        class="shrink-0 text-muted transition-all group-hover:translate-x-0.5"
                      />
                    </button>
                  </div>

                  <!-- Subreddit Lists -->
                  <div class="flex-1 min-h-0 overflow-y-auto px-3 pb-4 scrollbar-hide">
                    <div class="border-t border-strata-700/70 pt-3">
                      <div class="flex items-center justify-between px-3 pb-2">
                        <span class="text-[12px] uppercase tracking-[0.16em]"> Selected </span>
                        <span class="text-[12px]">
                          {{ selectedSubredditRows.length }}/{{ MAX_SELECTED_SUBREDDITS }}
                        </span>
                      </div>

                      <div v-if="selectedSubredditRows.length > 0" class="space-y-0.5">
                        <div
                          v-for="subreddit in selectedSubredditRows"
                          :key="subreddit"
                          class="flex items-center gap-2 rounded-xl px-3 py-2 text-secondary transition-all hover:bg-strata-750 hover:text-primary"
                        >
                          <button
                            type="button"
                            class="flex min-w-0 flex-1 items-center gap-3 text-left"
                            @click.stop="toggleSubreddit(subreddit)"
                          >
                            <div
                              class="flex h-4.5 w-4.5 shrink-0 items-center justify-center rounded-[5px] bg-info text-primary"
                            >
                              <Check :size="12" />
                            </div>
                            <span class="min-w-0 flex-1 truncate text-[16px] leading-5">
                              r/{{ subreddit }}
                            </span>
                          </button>
                          <button
                            type="button"
                            class="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-muted transition-all hover:bg-strata-800 hover:text-primary"
                            :aria-label="`Toggle favorite for r/${subreddit}`"
                            :disabled="!canToggleFavoriteSubreddit(subreddit)"
                            @click.stop="toggleFavoriteSubreddit(subreddit)"
                          >
                            <Star
                              :size="14"
                              :class="[
                                'transition-all',
                                subredditFavoritesStore.isFavorite(subreddit)
                                  ? 'fill-current text-primary'
                                  : canToggleFavoriteSubreddit(subreddit)
                                    ? 'text-subtle'
                                    : 'text-subtle opacity-40',
                              ]"
                            />
                          </button>
                        </div>
                      </div>

                      <div v-else class="px-3 py-2 text-muted">No subreddits selected</div>
                    </div>
                  </div>
                </div>
              </Teleport>

              <Teleport to="body">
                <div
                  v-if="subredditOpen && favoritesSubmenuOpen"
                  class="dropdown-subreddit fixed w-[272px] max-w-[calc(100vw-2rem)] bg-elevated border border-strata-700 rounded-[22px] shadow-[0_24px_52px_-36px_rgba(0,0,0,0.62)] overflow-hidden z-[105] flex flex-col"
                  :style="{
                    top: `${favoritesSubmenuPos.top}px`,
                    left: `${favoritesSubmenuPos.left}px`,
                    maxHeight: `${Math.min(favoritesSubmenuPos.maxHeight, favoritesSubmenuTargetHeight)}px`,
                  }"
                  @mouseenter="openFavoritesSubmenu"
                  @mouseleave="scheduleFavoritesSubmenuClose"
                >
                  <div
                    class="flex items-center justify-between border-b border-strata-700/70 px-4 py-3"
                  >
                    <span class="text-[12px] uppercase tracking-[0.16em]">Favorites</span>
                    <!-- <span class="text-[12px]">
                      {{ favoriteSubreddits.length }}/{{ MAX_FAVORITE_SUBREDDITS }}
                    </span> -->
                  </div>

                  <div class="flex-1 overflow-y-auto px-2 py-2 scrollbar-hide">
                    <div v-if="favoriteSubreddits.length > 0" class="space-y-0.5">
                      <div
                        v-for="subreddit in favoriteSubreddits"
                        :key="subreddit"
                        class="flex items-center gap-2 rounded-xl px-3 py-2 text-secondary transition-all"
                        :class="
                          canToggleSubredditSelection(subreddit)
                            ? 'hover:bg-strata-750 hover:text-primary'
                            : 'opacity-70'
                        "
                      >
                        <button
                          type="button"
                          class="flex min-w-0 flex-1 items-center gap-3 text-left disabled:cursor-not-allowed"
                          :disabled="!canToggleSubredditSelection(subreddit)"
                          @click.stop="toggleSubreddit(subreddit)"
                        >
                          <div
                            v-if="isSubredditSelected(subreddit)"
                            class="flex h-4.5 w-4.5 shrink-0 items-center justify-center rounded-[5px] bg-info text-primary"
                          >
                            <Check :size="12" />
                          </div>
                          <div
                            v-else
                            class="flex h-4.5 w-4.5 shrink-0 items-center justify-center rounded-[5px] border border-strata-600"
                          />
                          <span class="min-w-0 flex-1 truncate text-[16px] leading-5">
                            r/{{ subreddit }}
                          </span>
                        </button>
                        <button
                          type="button"
                          class="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-muted transition-all hover:bg-strata-800 hover:text-primary"
                          :aria-label="`Remove r/${subreddit} from favorites`"
                          @click.stop="toggleFavoriteSubreddit(subreddit)"
                        >
                          <Star :size="14" class="fill-current text-primary" />
                        </button>
                      </div>
                    </div>

                    <div v-else class="px-3 py-2 text-[13px] text-muted">No favorites</div>
                  </div>
                </div>
              </Teleport>
            </div>
          </div>

          <!-- Right: Filters + Search Button -->
          <div class="flex items-center gap-2 flex-shrink-0">
            <!-- Filters Dropdown (Time + Reach) - Hidden in review mining mode -->
            <div v-if="selectedMode !== 'review_mining'" class="relative dropdown-filters">
              <button
                ref="filtersButtonRef"
                @click.stop="toggleFiltersPopup"
                class="flex items-center gap-1.5 px-2.5 py-1.5 hover:bg-elevated rounded-lg text-sm text-secondary hover:text-primary transition-all"
              >
                <SlidersHorizontal :size="14" class="text-muted" />
                <span class="text-xs hidden sm:inline">{{ filtersLabelCompact }}</span>
                <ChevronDown :size="12" class="text-subtle" />
              </button>

              <!-- Filters Popup -->
              <Teleport to="body">
                <div
                  v-if="filtersOpen"
                  class="dropdown-filters fixed w-[calc(100vw-2rem)] max-w-[600px] bg-elevated border border-strata-700 rounded-2xl shadow-[0_24px_56px_-38px_rgba(0,0,0,0.66)] overflow-hidden z-100"
                  :style="{
                    top: `${filtersPopupPos.top}px`,
                    left: `${filtersPopupPos.left}px`,
                    maxHeight: `${filtersPopupPos.maxHeight}px`,
                  }"
                >
                  <!-- Stacked layout: Time on top, Results below -->
                  <div class="p-4 space-y-4 max-h-[70vh] overflow-y-auto">
                    <!-- Time Period Section -->
                    <div>
                      <div class="text-[11px] uppercase font-medium text-muted mb-2">
                        Time Period
                      </div>
                      <div class="grid grid-cols-4 md:grid-cols-7 gap-1.5">
                        <button
                          v-for="option in timeRangeOptions"
                          :key="option.id"
                          @click.stop="selectTimeRange(option.id)"
                          :disabled="!isTimeRangeAvailable(option.id)"
                          :aria-disabled="!isTimeRangeAvailable(option.id)"
                          class="px-2.5 py-1.5 rounded-xl text-[11px] font-medium transition-all text-center border"
                          :class="
                            !isTimeRangeAvailable(option.id)
                              ? 'bg-strata-900 border-strata-800/90 text-subtle opacity-55 cursor-not-allowed'
                              : selectedTimeRange === option.id
                                ? 'bg-info border-info text-primary'
                                : 'bg-strata-800 border-strata-700 text-secondary hover:bg-strata-750 hover:text-primary'
                          "
                        >
                          {{ option.label }}
                        </button>
                      </div>
                      <p
                        v-if="showProUpgradeHints && hasLockedTimeRanges"
                        class="mt-2 text-xs text-tertiary"
                      >
                        Past 3 months and longer unlock on Pro.
                        <RouterLink
                          v-if="proUpgradePath"
                          :to="proUpgradePath"
                          class="ml-1 font-medium text-primary underline decoration-strata-600 underline-offset-4 hover:decoration-primary"
                        >
                          Upgrade to Pro
                        </RouterLink>
                      </p>
                    </div>

                    <!-- Divider -->
                    <div class="h-px bg-strata-700"></div>

                    <!-- Results Section -->
                    <div>
                      <div class="text-[11px] uppercase font-medium text-muted mb-2">
                        Search Depth
                      </div>
                      <div class="grid grid-cols-1 md:grid-cols-3 gap-2">
                        <button
                          v-for="option in reachOptions"
                          :key="option.id"
                          @click.stop="selectReach(option.id)"
                          :disabled="!isReachAvailable(option.id)"
                          :aria-disabled="!isReachAvailable(option.id)"
                          class="flex flex-col items-start p-2.5 rounded-xl text-left transition-all border"
                          :class="
                            !isReachAvailable(option.id)
                              ? 'bg-strata-900 border-strata-800/90 opacity-55 cursor-not-allowed'
                              : selectedReach === option.id
                                ? 'bg-info border-info hover:-translate-y-px'
                                : 'bg-strata-800 border-strata-700 hover:bg-strata-750 hover:-translate-y-px'
                          "
                        >
                          <div class="flex items-center gap-2 w-full mb-0.5">
                            <component
                              :is="option.icon"
                              :size="14"
                              :class="
                                !isReachAvailable(option.id)
                                  ? 'text-subtle'
                                  : selectedReach === option.id
                                    ? 'text-primary'
                                    : 'text-secondary'
                              "
                            />
                            <span
                              class="text-[13px] font-semibold"
                              :class="!isReachAvailable(option.id) ? 'text-muted' : 'text-primary'"
                            >
                              {{ option.name }}
                            </span>
                            <span
                              class="ml-auto text-[10px] font-medium px-1.5 py-0.5 rounded"
                              :class="
                                !isReachAvailable(option.id)
                                  ? 'bg-strata-800 text-subtle'
                                  : selectedReach === option.id
                                    ? 'bg-strata-900/20 text-primary'
                                    : 'bg-strata-700 text-muted'
                              "
                            >
                              {{ option.count }}
                            </span>
                          </div>
                          <p
                            class="text-[11px] leading-relaxed"
                            :class="
                              !isReachAvailable(option.id)
                                ? 'text-subtle'
                                : selectedReach === option.id
                                  ? 'text-secondary'
                                  : 'text-muted'
                            "
                          >
                            {{
                              isReachAvailable(option.id)
                                ? option.description
                                : 'Unavailable for the selected time period'
                            }}
                          </p>
                        </button>
                      </div>
                      <p
                        v-if="showProUpgradeHints && hasLockedReaches"
                        class="mt-2 text-xs text-tertiary"
                      >
                        500-result depth unlocks on Pro with longer history windows.
                        <RouterLink
                          v-if="proUpgradePath"
                          :to="proUpgradePath"
                          class="ml-1 font-medium text-primary underline decoration-strata-600 underline-offset-4 hover:decoration-primary"
                        >
                          Upgrade to Pro
                        </RouterLink>
                      </p>
                    </div>
                  </div>
                </div>
              </Teleport>
            </div>

            <!-- Search Button -->
            <button
              @click="handleSearch"
              :disabled="!canSearch"
              class="flex items-center justify-center w-9 h-9 md:w-10 md:h-10 rounded-xl transition-all flex-shrink-0"
              :class="
                canSearch
                  ? 'bg-[var(--action-primary-bg)] hover:bg-[var(--action-primary-bg-hover)] hover:scale-108 text-base text-[var(--action-primary-text)] cursor-pointer shadow-[0_14px_26px_-20px_rgba(0,0,0,0.5)]'
                  : 'bg-strata-700 text-subtle cursor-not-allowed'
              "
            >
              <ArrowUp :size="18" class="md:hidden stroke-[2.5]" />
              <ArrowUp :size="20" class="hidden md:block stroke-[2.5]" />
            </button>
          </div>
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
      <div v-if="resultsCount === 0 && !hasSearched" class="mt-4 text-center">
        <p class="text-sm text-muted">
          <span v-if="selectedMode === 'keyword'">
            Separate keywords with semicolons for better results
          </span>
          <span v-else>Ask anything about user feedback, complaints, or feature requests</span>
        </p>
      </div>
    </Transition>
  </div>
</template>
