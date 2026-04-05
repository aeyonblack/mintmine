<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, shallowRef, watch } from 'vue'
import { Check, ChevronRight, Hash, Loader2, Network, Plus, RefreshCcw, Search, Star, X } from 'lucide-vue-next'

import {
  areSubredditSelectionsEqual,
  canSelectSubreddit,
  MAX_SELECTED_SUBREDDITS,
  isSubredditSelected,
  normalizeSelectedSubreddits,
  toggleSubredditSelection,
} from '@/features/reddit-map/selection'
import { MAX_FAVORITE_SUBREDDITS, useSubredditFavoritesStore } from '@/stores/subredditFavorites'

interface GraphSuggestion {
  html: string
  text: string
}

interface FocusedSubredditState {
  name: string
  neighbors: string[]
  totalNeighbors: number
  isSubgraphActive: boolean
  subgraphRoot: string | null
}

interface RendererStatus {
  phase: string
  message: string
}

interface RendererReadyPayload {
  nodeCount: number
  linkCount: number
  elapsedMs: number
}

interface RendererModePayload {
  isSubgraphActive: boolean
  root: string | null
}

interface HoverTooltipPayload {
  clientX: number
  clientY: number
  data: string
}

interface EmbeddedRenderer {
  loadGraph(path?: string): Promise<void>
  dispose(): void
  focusNode(nodeName: string): boolean
  clearFocus(): void
  search(query: string, limit?: number): Promise<GraphSuggestion[]>
  showRelated(nodeName: string): boolean
  exitSubgraphMode(refocusRoot?: boolean): void
  resetView(): void
  zoomIn(): void
  zoomOut(): void
}

interface Props {
  open: boolean
  initialSelectedSubreddits: string[]
  graphUrl?: string
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'apply', selectedSubreddits: string[]): void
}>()

const canvasRef = ref<HTMLCanvasElement | null>(null)
const renderer = shallowRef<EmbeddedRenderer | null>(null)
const subredditFavoritesStore = useSubredditFavoritesStore()

const ready = ref(false)
const isInitializing = ref(false)
const hasWebGLSupport = ref(true)
const errorMessage = ref<string | null>(null)
const statusMessage = ref('Loading subreddit map...')

const graphStats = ref({
  nodeCount: 0,
  linkCount: 0,
})

const searchValue = ref('')
const searchSuggestions = ref<GraphSuggestion[]>([])
const activeSuggestionIndex = ref(0)
const focusedSubreddit = ref<string | null>(null)
const focusedNeighbors = ref<string[]>([])
const totalNeighbors = ref(0)
const draftSelectedSubreddits = ref<string[]>([])
const hoverTooltip = ref<{ x: number; y: number; label: string } | null>(null)
const isSubgraphActive = ref(false)
const subgraphRoot = ref<string | null>(null)

let rendererFactory:
  | null
  | ((
      canvas: HTMLCanvasElement,
      callbacks: {
        onStatus?: (payload: RendererStatus) => void
        onReady?: (payload: RendererReadyPayload) => void
        onError?: (error: Error) => void
        onHover?: (payload: HoverTooltipPayload | null) => void
        onFocus?: (payload: FocusedSubredditState | null) => void
        onModeChange?: (payload: RendererModePayload) => void
      },
    ) => EmbeddedRenderer) = null

let defaultGraphUrl = props.graphUrl || ''
let suggestionTimer: number | null = null
let suggestionRequestToken = 0

const selectedCount = computed(() => draftSelectedSubreddits.value.length)
const selectionLimitLabel = computed(() => `${selectedCount.value}/${MAX_SELECTED_SUBREDDITS}`)
const focusedSelected = computed(() =>
  focusedSubreddit.value
    ? isSubredditSelected(draftSelectedSubreddits.value, focusedSubreddit.value)
    : false,
)
const hasDraftChanges = computed(
  () =>
    !areSubredditSelectionsEqual(draftSelectedSubreddits.value, props.initialSelectedSubreddits),
)
const applyLabel = computed(() =>
  selectedCount.value === 0 ? 'Apply' : `Apply ${selectedCount.value}`,
)
const graphSummary = computed(() => {
  if (!ready.value) return statusMessage.value
  return `${graphStats.value.nodeCount.toLocaleString()} communities • ${graphStats.value.linkCount.toLocaleString()} relationships`
})
const visibleNeighbors = computed(() => focusedNeighbors.value.slice(0, 12))
const hiddenNeighborCount = computed(() =>
  Math.max(totalNeighbors.value - visibleNeighbors.value.length, 0),
)
const focusPillLabel = computed(() =>
  focusedSubreddit.value ? `Focused · r/${focusedSubreddit.value}` : 'Browse graph',
)
const statusPillLabel = computed(() => {
  if (!ready.value) return ''
  if (statusMessage.value.includes('not available')) return statusMessage.value
  return ''
})

watch(
  () => props.open,
  async (isOpen) => {
    if (isOpen) {
      syncDraftSelection()
      clearSearchInput()
      lockBodyScroll(true)

      await nextTick()
      if (!renderer.value) {
        await initializeRenderer()
      }
      return
    }

    hoverTooltip.value = null
    searchSuggestions.value = []
    lockBodyScroll(false)
  },
  { immediate: true },
)

watch(searchValue, (value) => {
  if (!props.open) return

  if (suggestionTimer !== null) {
    window.clearTimeout(suggestionTimer)
  }

  if (!value.trim()) {
    searchSuggestions.value = []
    activeSuggestionIndex.value = 0
    return
  }

  suggestionTimer = window.setTimeout(() => {
    void updateSuggestions(value)
  }, 120)
})

onBeforeUnmount(() => {
  lockBodyScroll(false)
  if (suggestionTimer !== null) {
    window.clearTimeout(suggestionTimer)
  }
  renderer.value?.dispose()
})

function syncDraftSelection() {
  draftSelectedSubreddits.value = normalizeSelectedSubreddits(props.initialSelectedSubreddits)
}

function lockBodyScroll(locked: boolean) {
  document.body.style.overflow = locked ? 'hidden' : ''
}

function supportsWebGL(canvas: HTMLCanvasElement) {
  return Boolean(canvas.getContext('webgl') || canvas.getContext('experimental-webgl'))
}

async function initializeRenderer() {
  if (renderer.value || isInitializing.value || !canvasRef.value) return

  if (!supportsWebGL(canvasRef.value)) {
    hasWebGLSupport.value = false
    errorMessage.value = 'WebGL is unavailable in this browser, so the subreddit map cannot render.'
    return
  }

  isInitializing.value = true
  errorMessage.value = null
  ready.value = false

  try {
    if (!rendererFactory) {
      const module = await import('@/features/reddit-map/embeddedRedditMapRenderer.js')
      rendererFactory = module.default
      defaultGraphUrl = props.graphUrl || module.DEFAULT_REDDIT_MAP_GRAPH_URL
    }

    renderer.value = rendererFactory(canvasRef.value, {
      onStatus(payload) {
        statusMessage.value = payload.message
      },
      onReady(payload) {
        ready.value = true
        isInitializing.value = false
        errorMessage.value = null
        graphStats.value = {
          nodeCount: payload.nodeCount,
          linkCount: payload.linkCount,
        }
      },
      onError(error) {
        ready.value = false
        isInitializing.value = false
        errorMessage.value = error.message
      },
      onHover(payload) {
        hoverTooltip.value = payload
          ? {
              x: payload.clientX,
              y: payload.clientY,
              label: payload.data,
            }
          : null
      },
      onFocus(payload) {
        focusedSubreddit.value = payload?.name ?? null
        focusedNeighbors.value = payload?.neighbors ?? []
        totalNeighbors.value = payload?.totalNeighbors ?? 0
      },
      onModeChange(payload) {
        isSubgraphActive.value = payload.isSubgraphActive
        subgraphRoot.value = payload.root
      },
    })

    await renderer.value.loadGraph(props.graphUrl || defaultGraphUrl)
    isInitializing.value = false
  } catch (error) {
    ready.value = false
    isInitializing.value = false
    errorMessage.value =
      error instanceof Error ? error.message : 'Unable to load the subreddit relationship map.'
  }
}

async function updateSuggestions(query: string) {
  if (!renderer.value || !ready.value) return

  const requestToken = ++suggestionRequestToken
  const suggestions = await renderer.value.search(query, 12)

  if (requestToken !== suggestionRequestToken) return

  searchSuggestions.value = suggestions
  activeSuggestionIndex.value = 0
}

function handleSuggestionPick(suggestion: GraphSuggestion) {
  focusSubreddit(suggestion.text)
}

function handleSearchKeydown(event: KeyboardEvent) {
  if (event.key === 'ArrowDown' && searchSuggestions.value.length > 0) {
    event.preventDefault()
    activeSuggestionIndex.value = (activeSuggestionIndex.value + 1) % searchSuggestions.value.length
    return
  }

  if (event.key === 'ArrowUp' && searchSuggestions.value.length > 0) {
    event.preventDefault()
    activeSuggestionIndex.value =
      (activeSuggestionIndex.value - 1 + searchSuggestions.value.length) %
      searchSuggestions.value.length
    return
  }

  if (event.key === 'Enter') {
    event.preventDefault()

    if (searchSuggestions.value.length > 0) {
      handleSuggestionPick(searchSuggestions.value[activeSuggestionIndex.value])
      return
    }

    focusSubreddit(searchValue.value)
    return
  }

  if (event.key === 'Escape') {
    if (searchValue.value) {
      clearSearchInput()
      return
    }

    handleClose()
  }
}

function focusSubreddit(rawValue: string) {
  const searchTerm = extractSearchSubreddit(rawValue)
  if (!searchTerm || !renderer.value) return

  const didFocus = renderer.value.focusNode(rawValue)
  if (!didFocus) {
    statusMessage.value = `r/${searchTerm} is not available in the map dataset.`
    return
  }

  searchValue.value = focusedSubreddit.value ?? searchTerm
  statusMessage.value = `Focused r/${focusedSubreddit.value ?? searchTerm}.`
  searchSuggestions.value = []
}

function handleToggleFocusedSubreddit() {
  if (!focusedSubreddit.value) return
  toggleDraftSubreddit(focusedSubreddit.value)
}

function handleRemoveSelectedSubreddit(subreddit: string) {
  toggleDraftSubreddit(subreddit)
}

function handleResetView() {
  if (isSubgraphActive.value) {
    renderer.value?.exitSubgraphMode(false)
    return
  }

  renderer.value?.resetView()
}
function handleRelatedView() {
  if (!renderer.value) return

  if (isSubgraphActive.value) {
    renderer.value.exitSubgraphMode()
    return
  }

  if (!focusedSubreddit.value) return
  renderer.value.showRelated(focusedSubreddit.value)
}

function handleRetry() {
  if (!renderer.value) {
    void initializeRenderer()
    return
  }

  errorMessage.value = null
  ready.value = false
  isInitializing.value = true
  void renderer.value
    .loadGraph(props.graphUrl || defaultGraphUrl)
    .then(() => {
      isInitializing.value = false
    })
    .catch((error: unknown) => {
      isInitializing.value = false
      errorMessage.value =
        error instanceof Error ? error.message : 'Unable to reload the subreddit map.'
    })
}

function handleApply() {
  emit('apply', normalizeSelectedSubreddits(draftSelectedSubreddits.value))
}

function handleSearchSubmit() {
  focusSubreddit(searchValue.value)
}

function handleClose() {
  emit('close')
}

function clearSearchInput() {
  searchValue.value = ''
  searchSuggestions.value = []
  activeSuggestionIndex.value = 0
}

function toggleDraftSubreddit(subreddit: string) {
  if (!canToggleDraftSubreddit(subreddit)) return
  draftSelectedSubreddits.value = toggleSubredditSelection(draftSelectedSubreddits.value, subreddit)
}

function clearDraftSelection() {
  draftSelectedSubreddits.value = []
}

function isDraftSelected(subreddit: string) {
  return isSubredditSelected(draftSelectedSubreddits.value, subreddit)
}

function isFavoriteSubreddit(subreddit: string) {
  return subredditFavoritesStore.isFavorite(subreddit)
}

function canToggleDraftSubreddit(subreddit: string) {
  return canSelectSubreddit(draftSelectedSubreddits.value, subreddit)
}

function canToggleFavoriteSubreddit(subreddit: string) {
  return subredditFavoritesStore.canAddFavorite(subreddit)
}

function toggleFavoriteSubreddit(subreddit: string) {
  if (!canToggleFavoriteSubreddit(subreddit)) return
  subredditFavoritesStore.toggleFavorite(subreddit)
}

function extractSearchSubreddit(rawValue: string) {
  return rawValue
    .split('+')[0]
    .trim()
    .replace(/^\/?r\//i, '')
}
</script>

<template>
  <Teleport to="body">
    <div
      class="fixed inset-0 z-[120] transition-opacity duration-200"
      :class="open ? 'pointer-events-auto opacity-100' : 'pointer-events-none opacity-0'"
    >
      <div
        class="absolute inset-0 bg-[rgba(10,10,9,0.5)] backdrop-blur-[6px]"
        @click="handleClose"
      />

      <div class="absolute inset-0 flex items-center justify-center p-3 sm:p-4">
        <section
          class="relative flex h-[min(92vh,920px)] w-full max-w-[1440px] flex-col overflow-hidden rounded-[30px] border border-strata-700/80 bg-[rgba(37,36,34,0.94)] font-mono shadow-[0_38px_104px_-50px_rgba(0,0,0,0.82)] backdrop-blur-2xl transition-all duration-300"
          :class="open ? 'translate-y-0 scale-100' : 'translate-y-4 scale-[0.985]'"
          @click.stop
        >
          <header class="border-b border-strata-700/70 px-4 py-4 sm:px-6">
            <div class="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
              <div class="min-w-0">
                <p class="text-[10px] uppercase tracking-[0.32em] text-muted">Reddit Map</p>
                <h2 class="mt-3 text-lg font-semibold tracking-[0.02em] text-primary sm:text-xl">
                  Explore Reddit Communities
                </h2>
                <!-- <p class="mt-3 max-w-3xl text-sm leading-6 text-secondary">
                  Search the relationship graph, inspect connected subreddits, and stage a precise
                  set of communities before applying them back to search.
                </p> -->
              </div>

              <div class="flex items-center justify-end gap-2">
                <button class="button-ghost button-sm !font-mono" @click="handleClose">
                  Cancel
                </button>
                <button
                  class="button-primary button-sm !font-mono"
                  :disabled="!ready || !hasDraftChanges"
                  @click="handleApply"
                >
                  {{ applyLabel }}
                </button>
              </div>
            </div>
          </header>

          <div class="flex min-h-0 flex-1 flex-col lg:flex-row">
            <div class="relative flex min-h-[360px] flex-1 flex-col bg-base/20">
              <div class="border-b border-strata-800/85 px-4 py-4 sm:px-5">
                <div class="flex flex-col gap-3">
                  <div class="relative">
                    <div
                      class="group flex items-center gap-3 rounded-[22px] border border-strata-700/85 bg-[rgba(23,22,20,0.92)] px-3 py-3 shadow-[0_10px_24px_-22px_rgba(0,0,0,0.76)] transition-all focus-within:border-info/50 focus-within:bg-[rgba(18,18,17,0.96)]"
                    >
                      <div
                        class="flex h-10 w-10 shrink-0 items-center justify-center rounded-[16px] border border-strata-700 bg-strata-900 text-info"
                      >
                        <Search :size="16" />
                      </div>

                      <div class="min-w-0 flex-1">
                        <input
                          v-model="searchValue"
                          type="text"
                          class="w-full bg-transparent text-[14px] leading-6 text-primary placeholder:text-muted focus:outline-none"
                          placeholder="r/SaaS, Startups, ProductManagement..."
                          @keydown="handleSearchKeydown"
                        />
                      </div>

                      <button
                        v-if="searchValue"
                        class="flex h-9 w-9 shrink-0 items-center justify-center rounded-[14px] border border-transparent text-muted transition-all hover:border-strata-700 hover:bg-strata-900 hover:text-primary"
                        aria-label="Clear subreddit search"
                        @click="clearSearchInput"
                      >
                        <X :size="14" />
                      </button>

                      <button
                        class="shrink-0 rounded-[16px] border border-[rgba(255,255,255,0.08)] bg-[#f4f2ed] px-4 py-2.5 text-[10px] font-semibold uppercase tracking-[0.18em] text-[#181715] transition hover:bg-[#ebe8e1] disabled:cursor-not-allowed disabled:opacity-45"
                        :disabled="!ready || !searchValue.trim()"
                        @click="handleSearchSubmit"
                      >
                        Locate
                      </button>
                    </div>

                    <div
                      v-if="searchSuggestions.length > 0"
                      class="absolute inset-x-0 top-[calc(100%+0.75rem)] z-20 overflow-hidden rounded-[24px] border border-strata-700/90 bg-[rgba(24,23,21,0.97)] shadow-[0_24px_56px_-34px_rgba(0,0,0,0.82)] backdrop-blur-2xl"
                    >
                      <div
                        class="border-b border-strata-800/85 px-4 py-2.5 text-[10px] uppercase tracking-[0.28em] text-muted"
                      >
                        Map matches
                      </div>

                      <button
                        v-for="(suggestion, index) in searchSuggestions"
                        :key="suggestion.text"
                        class="flex w-full items-center gap-3 px-4 py-3 text-left transition-colors"
                        :class="
                          activeSuggestionIndex === index
                            ? 'bg-info/12 text-primary'
                            : 'text-secondary hover:bg-strata-750 hover:text-primary'
                        "
                        @click="handleSuggestionPick(suggestion)"
                      >
                        <span
                          class="flex h-9 w-9 shrink-0 items-center justify-center rounded-[16px] border border-strata-700 bg-strata-900 text-info"
                        >
                          <Hash :size="14" />
                        </span>

                        <span class="min-w-0 flex-1">
                          <span class="block truncate text-sm leading-5" v-html="suggestion.html" />
                          <span
                            class="mt-1 block text-[10px] uppercase tracking-[0.18em] text-muted"
                          >
                            Jump to community
                          </span>
                        </span>

                        <ChevronRight :size="14" class="shrink-0 text-muted" />
                      </button>
                    </div>
                  </div>

                  <div class="flex flex-wrap items-center gap-2 text-[11px]">
                    <span
                      class="rounded-full border border-strata-700 bg-strata-900/72 px-3 py-1.5 text-secondary"
                    >
                      {{ graphSummary }}
                    </span>
                    <span
                      class="rounded-full border border-strata-700 bg-strata-900/72 px-3 py-1.5"
                    >
                      {{ focusPillLabel }}
                    </span>
                    <span
                      v-if="statusPillLabel"
                      class="rounded-full border border-info/30 bg-info/10 px-3 py-1.5 text-primary"
                    >
                      {{ statusPillLabel }}
                    </span>
                  </div>
                </div>
              </div>

              <div class="relative min-h-0 flex-1">
                <canvas
                  ref="canvasRef"
                  tabindex="0"
                  class="h-full w-full outline-none"
                  aria-label="Interactive Reddit relationship map"
                />

                <div
                  v-if="isInitializing && !ready"
                  class="absolute inset-0 flex items-center justify-center bg-[rgba(19,18,17,0.82)] backdrop-blur-sm"
                >
                  <div class="flex max-w-sm flex-col items-center gap-3 px-4 text-center">
                    <Loader2 :size="34" class="animate-spin text-info" />
                    <div>
                      <p class="text-base font-medium text-primary">Loading subreddit map</p>
                      <p class="mt-2 text-sm leading-6 text-secondary">{{ statusMessage }}</p>
                    </div>
                  </div>
                </div>

                <div
                  v-else-if="errorMessage"
                  class="absolute inset-0 flex items-center justify-center bg-[rgba(19,18,17,0.88)] px-4 backdrop-blur-sm"
                >
                  <div class="card-elevated w-full max-w-md p-6 text-center">
                    <div
                      class="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-strata-900 text-primary"
                    >
                      <RefreshCcw :size="20" />
                    </div>
                    <h3 class="text-lg font-semibold text-primary">Map unavailable</h3>
                    <p class="mt-2 text-sm leading-6 text-secondary">{{ errorMessage }}</p>
                    <div class="mt-5 flex items-center justify-center gap-3">
                      <button class="button-secondary button-sm !font-mono" @click="handleClose">
                        Close
                      </button>
                      <button class="button-primary button-sm !font-mono" @click="handleRetry">
                        Retry
                      </button>
                    </div>
                  </div>
                </div>

                <div
                  v-else-if="!hasWebGLSupport"
                  class="absolute inset-0 flex items-center justify-center bg-[rgba(19,18,17,0.88)] px-4 backdrop-blur-sm"
                >
                  <div class="card-elevated w-full max-w-md p-6 text-center">
                    <div
                      class="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-strata-900 text-primary"
                    >
                      <Network :size="20" />
                    </div>
                    <h3 class="text-lg font-semibold text-primary">WebGL is required</h3>
                    <p class="mt-2 text-sm leading-6 text-secondary">
                      This embedded map needs WebGL support. You can still add subreddits manually
                      in the standard picker.
                    </p>
                    <div class="mt-5 flex items-center justify-center">
                      <button class="button-secondary button-sm !font-mono" @click="handleClose">
                        Close
                      </button>
                    </div>
                  </div>
                </div>

                <div
                  v-else-if="ready && !focusedSubreddit"
                  class="pointer-events-none absolute left-4 top-4 max-w-sm rounded-[20px] border border-strata-700/85 bg-[rgba(20,19,18,0.78)] px-4 py-3 text-sm leading-6 text-secondary shadow-[0_18px_34px_-26px_rgba(0,0,0,0.66)] backdrop-blur-xl"
                >
                  Click any node to inspect it, stage it for search, or move through its
                  neighborhood.
                </div>

                <div
                  v-if="ready && !errorMessage && hasWebGLSupport"
                  class="absolute bottom-4 right-4"
                >
                  <button
                    class="flex h-11 w-11 items-center justify-center rounded-[18px] border border-strata-700/90 bg-[rgba(20,19,18,0.84)] text-primary shadow-[0_14px_28px_-22px_rgba(0,0,0,0.68)] transition-all hover:border-info/35 hover:text-info disabled:cursor-not-allowed disabled:opacity-45"
                    aria-label="Reset view"
                    :disabled="!ready"
                    @click="handleResetView"
                  >
                    <RefreshCcw :size="15" />
                  </button>
                </div>

                <div
                  v-if="hoverTooltip && open"
                  class="pointer-events-none fixed z-[130] rounded-[16px] border border-strata-700/90 bg-[rgba(19,18,17,0.95)] px-3 py-2 text-sm font-medium text-primary shadow-[0_18px_38px_-28px_rgba(0,0,0,0.78)] backdrop-blur-xl"
                  :style="{
                    left: `${hoverTooltip.x + 12}px`,
                    top: `${hoverTooltip.y + 12}px`,
                  }"
                >
                  r/{{ hoverTooltip.label }}
                </div>
              </div>
            </div>

            <aside
              class="flex w-full shrink-0 flex-col border-t border-strata-700/70 bg-[rgba(26,25,23,0.92)] lg:w-[332px] lg:border-l lg:border-t-0"
            >
              <div class="border-b border-strata-800/85 px-4 py-3 sm:px-4">
                <p class="text-[10px] uppercase tracking-[0.3em] text-muted">Inspector</p>
                <p class="mt-1.5 text-[13px] leading-5 text-secondary">
                  {{
                    focusedSubreddit
                      ? `Focused on r/${focusedSubreddit}`
                      : 'Select a community to inspect it.'
                  }}
                </p>
              </div>

              <div class="subreddit-map-scroll flex-1 overflow-y-auto">
                <section class="border-b border-strata-800/85 px-4 py-4 text-[13px] sm:px-4">
                  <div class="flex items-start justify-between gap-3">
                    <div class="min-w-0">
                      <p class="text-[10px] uppercase tracking-[0.28em] text-muted">
                        Focused community
                      </p>
                      <template v-if="focusedSubreddit">
                        <h3 class="mt-2 truncate text-[18px] leading-none text-primary">
                          r/{{ focusedSubreddit }}
                        </h3>
                        <p
                          class="mt-2 text-[11px] uppercase tracking-[0.18em]"
                          :class="focusedSelected ? 'text-info' : 'text-muted'"
                        >
                          {{ focusedSelected ? 'In queue' : 'Not queued' }}
                        </p>
                      </template>
                      <p v-else class="mt-2 text-[13px] leading-5 text-secondary">No selection</p>
                    </div>

                    <div class="shrink-0 text-right">
                      <p class="text-[10px] uppercase tracking-[0.22em] text-muted">Links</p>
                      <p class="mt-1 text-[13px] text-primary">{{ totalNeighbors }}</p>
                    </div>
                  </div>

                  <div v-if="focusedSubreddit" class="mt-3 grid grid-cols-[1fr_auto] gap-2">
                    <button
                      class="flex w-full items-center justify-center gap-2 rounded-[16px] border px-3 py-2.5 text-[13px] font-medium transition-all"
                      :class="
                        focusedSelected
                          ? 'border-info/35 bg-info/10 text-primary hover:bg-info/14'
                          : canToggleDraftSubreddit(focusedSubreddit)
                            ? 'border-strata-700 bg-transparent text-primary hover:border-info/35'
                            : 'border-strata-700 bg-transparent text-muted opacity-50'
                      "
                      :disabled="!canToggleDraftSubreddit(focusedSubreddit)"
                      @click="handleToggleFocusedSubreddit"
                    >
                      <Check v-if="focusedSelected" :size="15" />
                      <Plus v-else :size="15" />
                      <span>{{ focusedSelected ? 'Remove from queue' : 'Add to queue' }}</span>
                    </button>

                    <button
                      class="flex h-full items-center justify-center rounded-[16px] border border-strata-700 px-3 text-secondary transition-all hover:border-info/35 hover:text-primary"
                      :class="!canToggleFavoriteSubreddit(focusedSubreddit) ? 'opacity-45' : ''"
                      :aria-label="`Toggle favorite for r/${focusedSubreddit}`"
                      :disabled="!canToggleFavoriteSubreddit(focusedSubreddit)"
                      @click="toggleFavoriteSubreddit(focusedSubreddit)"
                    >
                      <Star
                        :size="15"
                        :class="[
                          'transition-all',
                          isFavoriteSubreddit(focusedSubreddit) ? 'fill-current text-primary' : 'text-subtle',
                        ]"
                      />
                    </button>
                  </div>
                </section>

                <section class="border-b border-strata-800/85 px-4 py-4 text-[13px] sm:px-4">
                  <div class="flex items-center justify-between gap-3">
                    <div>
                      <p class="text-[10px] uppercase tracking-[0.28em] text-muted">
                        Selection queue
                      </p>
                      <p class="mt-1 text-[13px] leading-5 text-secondary">
                        {{ selectionLimitLabel }} staged
                      </p>
                    </div>

                    <button
                      v-if="selectedCount > 0"
                      class="rounded-full border border-strata-700 bg-transparent px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.18em] text-secondary transition-all hover:border-info/35 hover:text-primary"
                      @click="clearDraftSelection"
                    >
                      Clear
                    </button>
                  </div>

                  <div v-if="draftSelectedSubreddits.length > 0" class="mt-3 space-y-1.5">
                    <div
                      v-for="subreddit in draftSelectedSubreddits"
                      :key="subreddit"
                      class="flex items-center gap-2 rounded-[14px] px-2 py-2 transition-colors hover:bg-strata-900/45"
                    >
                      <button class="min-w-0 flex-1 text-left" @click="focusSubreddit(subreddit)">
                        <span class="truncate text-[13px] text-primary">r/{{ subreddit }}</span>
                        <span
                          class="mt-0.5 block text-[11px]"
                          :class="focusedSubreddit === subreddit ? 'text-info' : 'text-muted'"
                        >
                          {{ focusedSubreddit === subreddit ? 'Focused' : 'Center on map' }}
                        </span>
                      </button>

                      <button
                        class="flex h-8 w-8 shrink-0 items-center justify-center rounded-[12px] text-muted transition-all hover:bg-strata-900 hover:text-primary"
                        :class="!canToggleFavoriteSubreddit(subreddit) ? 'opacity-45' : ''"
                        :aria-label="`Toggle favorite for r/${subreddit}`"
                        :disabled="!canToggleFavoriteSubreddit(subreddit)"
                        @click="toggleFavoriteSubreddit(subreddit)"
                      >
                        <Star
                          :size="13"
                          :class="[
                            'transition-all',
                            isFavoriteSubreddit(subreddit) ? 'fill-current text-primary' : 'text-subtle',
                          ]"
                        />
                      </button>

                      <button
                        class="flex h-8 w-8 shrink-0 items-center justify-center rounded-[12px] text-muted transition-all hover:bg-strata-900 hover:text-primary"
                        :aria-label="`Remove r/${subreddit}`"
                        @click="handleRemoveSelectedSubreddit(subreddit)"
                      >
                        <X :size="13" />
                      </button>
                    </div>
                  </div>

                  <p v-else class="mt-3 text-[13px] leading-5 text-secondary">Queue is empty.</p>
                </section>

                <section class="px-4 py-4 text-[13px] sm:px-4">
                  <div class="flex items-center justify-between gap-3">
                    <div>
                      <p class="text-[10px] uppercase tracking-[0.28em] text-muted">
                        Connected communities
                      </p>
                      <p class="mt-1 text-[13px] leading-5 text-secondary">
                        {{ totalNeighbors }} visible
                      </p>
                    </div>
                  </div>

                  <div v-if="visibleNeighbors.length > 0" class="mt-3 space-y-1.5">
                    <div
                      v-for="neighbor in visibleNeighbors"
                      :key="neighbor"
                      class="flex items-center gap-2 rounded-[14px] px-2 py-2 transition-colors hover:bg-strata-900/45"
                    >
                      <button class="min-w-0 flex-1 text-left" @click="focusSubreddit(neighbor)">
                        <span class="flex items-center gap-2 text-[13px] text-primary">
                          <ChevronRight :size="13" class="shrink-0 text-info" />
                          <span class="truncate">r/{{ neighbor }}</span>
                        </span>
                        <span
                          class="mt-0.5 block text-[11px]"
                          :class="isDraftSelected(neighbor) ? 'text-info' : 'text-muted'"
                        >
                          {{ isDraftSelected(neighbor) ? 'Queued' : 'Inspect or add' }}
                        </span>
                      </button>

                      <button
                        class="flex h-8 w-8 shrink-0 items-center justify-center rounded-[12px] text-muted transition-all hover:bg-strata-900 hover:text-primary"
                        :class="!canToggleFavoriteSubreddit(neighbor) ? 'opacity-45' : ''"
                        :aria-label="`Toggle favorite for r/${neighbor}`"
                        :disabled="!canToggleFavoriteSubreddit(neighbor)"
                        @click="toggleFavoriteSubreddit(neighbor)"
                      >
                        <Star
                          :size="13"
                          :class="[
                            'transition-all',
                            isFavoriteSubreddit(neighbor) ? 'fill-current text-primary' : 'text-subtle',
                          ]"
                        />
                      </button>

                      <button
                        class="shrink-0 rounded-[12px] border px-2.5 py-1.5 text-[10px] font-semibold uppercase tracking-[0.16em] transition-all"
                        :class="
                          isDraftSelected(neighbor)
                            ? 'border-info/35 bg-info/10 text-primary hover:bg-info/14'
                            : canToggleDraftSubreddit(neighbor)
                              ? 'border-strata-700 bg-transparent text-secondary hover:border-info/35 hover:text-primary'
                              : 'border-strata-700 bg-transparent text-muted opacity-50'
                        "
                        :disabled="!canToggleDraftSubreddit(neighbor)"
                        @click="toggleDraftSubreddit(neighbor)"
                      >
                        {{ isDraftSelected(neighbor) ? 'Added' : 'Add' }}
                      </button>
                    </div>

                    <p
                      v-if="hiddenNeighborCount > 0"
                      class="pt-1 text-[10px] uppercase tracking-[0.18em] text-muted"
                    >
                      +{{ hiddenNeighborCount }} more in graph
                    </p>
                  </div>

                  <p v-else class="mt-3 text-[13px] leading-5 text-secondary">
                    {{ focusedSubreddit ? 'No visible neighbors here yet.' : 'Focus a community.' }}
                  </p>
                </section>
              </div>
            </aside>
          </div>
        </section>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.subreddit-map-scroll {
  scrollbar-width: thin;
  scrollbar-color: rgba(111, 151, 187, 0.35) rgba(48, 47, 44, 0.4);
}

.subreddit-map-scroll::-webkit-scrollbar {
  width: 10px;
}

.subreddit-map-scroll::-webkit-scrollbar-track {
  background: rgba(48, 47, 44, 0.4);
}

.subreddit-map-scroll::-webkit-scrollbar-thumb {
  border: 2px solid transparent;
  border-radius: 999px;
  background: rgba(111, 151, 187, 0.35);
  background-clip: padding-box;
}

.subreddit-map-scroll::-webkit-scrollbar-thumb:hover {
  background: rgba(111, 151, 187, 0.55);
  background-clip: padding-box;
}
</style>
