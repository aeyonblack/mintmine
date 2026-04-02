<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { X, Check, Search, Star, Loader2 } from 'lucide-vue-next'
import { searchApps } from '@/services/apps'
import { useToast } from '@/composables/useToast'
import { isApiError } from '@/types/api'
import type { AppMetadata } from '@/types/search'
import AppStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import GooglePlayIcon from '@/assets/google-play-svgrepo-com.svg'
import { isBillingErrorCode } from '@/utils/billingAccess'

interface Props {
  open: boolean
  query: string
  sources: string[]
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'confirm', selections: Record<string, string>): void
}>()

const toast = useToast()

// State
const isLoading = ref(false)
const candidates = ref<AppMetadata[]>([])
const selectedApps = ref<Record<string, string>>({}) // source -> app id

// Computed
const hasAppStoreSources = computed(() => {
  return props.sources.includes('googleplay') || props.sources.includes('appstore')
})

const googlePlayCandidates = computed(() => {
  return candidates.value.filter((app) => app.source === 'googleplay')
})

const appStoreCandidates = computed(() => {
  return candidates.value.filter((app) => app.source === 'appstore')
})

const canConfirm = computed(() => {
  // At least one app must be selected
  return Object.keys(selectedApps.value).length > 0
})

const selectedCount = computed(() => {
  return Object.keys(selectedApps.value).length
})

// Methods
const loadCandidates = async () => {
  isLoading.value = true
  
  try {
    // Call real API - no simulated delays!
    candidates.value = await searchApps({
      query: props.query,
      sources: props.sources.filter(s => s === 'googleplay' || s === 'appstore') as ('googleplay' | 'appstore')[],
      limit: 5,
    })
    
    if (candidates.value.length === 0) {
      toast.warning('No apps found matching your search')
    }
  } catch (error) {
    console.error('[AppSelectorModal] API error:', error)
    if (!(isApiError(error) && isBillingErrorCode(error.code))) {
      toast.error('Failed to search app stores. Please try again.')
    }
    candidates.value = []
  } finally {
    isLoading.value = false
  }
}

const selectApp = (source: string, appId: string) => {
  if (selectedApps.value[source] === appId) {
    // Deselect if already selected
    delete selectedApps.value[source]
    selectedApps.value = { ...selectedApps.value }
  } else {
    selectedApps.value = {
      ...selectedApps.value,
      [source]: appId,
    }
  }
}

const isAppSelected = (source: string, appId: string) => {
  return selectedApps.value[source] === appId
}

const handleConfirm = () => {
  emit('confirm', selectedApps.value)
}

const handleClose = () => {
  emit('close')
}

const formatRatingsCount = (count: number): string => {
  if (count >= 1_000_000_000) {
    return `${(count / 1_000_000_000).toFixed(1)}B+`
  }
  if (count >= 1_000_000) {
    return `${(count / 1_000_000).toFixed(1)}M+`
  }
  if (count >= 1_000) {
    return `${(count / 1_000).toFixed(1)}K+`
  }
  return count.toString()
}

// Track icons that failed to load for proper fallback display
const failedIcons = ref<Set<string>>(new Set())

const handleIconError = (appId: string) => {
  failedIcons.value.add(appId)
}

const shouldShowFallback = (app: AppMetadata) => {
  return !app.icon || failedIcons.value.has(app.id)
}

// Watch for modal open
watch(
  () => props.open,
  (isOpen) => {
    if (isOpen && hasAppStoreSources.value) {
      selectedApps.value = {}
      failedIcons.value.clear() // Reset failed icons for fresh load
      loadCandidates()
    }
  },
  { immediate: true }
)

// Prevent body scroll when modal is open
watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      document.body.style.overflow = 'hidden'
    } else {
      document.body.style.overflow = ''
    }
  }
)

onMounted(() => {
  if (props.open) {
    document.body.style.overflow = 'hidden'
  }
})
</script>

<template>
  <Teleport to="body">
    <Transition
      enter-active-class="transition-all duration-300 ease-out"
      leave-active-class="transition-all duration-200 ease-in"
      enter-from-class="opacity-0"
      leave-to-class="opacity-0"
    >
      <div
        v-if="open"
        class="fixed inset-0 z-50 flex items-center justify-center p-4"
      >
        <!-- Backdrop -->
        <div
          class="absolute inset-0 bg-black/60 backdrop-blur-sm"
          @click="handleClose"
        />

        <!-- Modal -->
        <Transition
          enter-active-class="transition-all duration-300 ease-out delay-75"
          leave-active-class="transition-all duration-200 ease-in"
          enter-from-class="opacity-0 scale-95 translate-y-4"
          leave-to-class="opacity-0 scale-95 translate-y-4"
        >
          <div
            v-if="open"
            class="relative w-full max-w-3xl max-h-[85vh] bg-elevated border border-strata-700 rounded-2xl shadow-2xl overflow-hidden flex flex-col"
          >
            <!-- Header -->
            <div class="flex items-center justify-between px-6 py-4 border-b border-strata-700">
              <div>
                <h2 class="text-lg font-semibold text-primary">Select Apps to Analyze</h2>
                <p class="text-sm text-muted mt-0.5">
                  Choose the correct apps for "<span class="text-secondary font-medium">{{ query }}</span>"
                </p>
              </div>
              <button
                @click="handleClose"
                class="p-2 rounded-xl hover:bg-strata-700 text-muted hover:text-primary transition-all"
              >
                <X :size="20" />
              </button>
            </div>

            <!-- Loading State -->
            <Transition
              enter-active-class="transition-opacity duration-300"
              leave-active-class="transition-opacity duration-200"
              enter-from-class="opacity-0"
              leave-to-class="opacity-0"
            >
              <div
                v-if="isLoading"
                class="flex-1 flex items-center justify-center py-16"
              >
                <div class="flex flex-col items-center gap-3">
                  <Loader2 :size="32" class="text-info animate-spin" />
                  <p class="text-sm text-muted">Searching app stores...</p>
                </div>
              </div>
            </Transition>

            <!-- Content -->
            <Transition
              enter-active-class="transition-all duration-300 delay-100"
              leave-active-class="transition-all duration-200"
              enter-from-class="opacity-0 translate-y-2"
              leave-to-class="opacity-0"
            >
              <div
                v-if="!isLoading"
                class="flex-1 overflow-y-auto p-6 space-y-6"
              >
                <!-- Google Play Section -->
                <div v-if="sources.includes('googleplay') && googlePlayCandidates.length > 0">
                  <div class="flex items-center gap-2 mb-3">
                    <img :src="GooglePlayIcon" alt="Google Play" class="w-5 h-5" />
                    <h3 class="text-sm font-semibold text-secondary uppercase tracking-wide">
                      Google Play
                    </h3>
                    <span class="text-xs text-muted">({{ googlePlayCandidates.length }} found)</span>
                  </div>

                  <div class="grid gap-3">
                    <button
                      v-for="app in googlePlayCandidates"
                      :key="app.id"
                      @click="selectApp('googleplay', app.id)"
                      class="group flex items-center gap-4 p-4 rounded-xl border transition-all duration-200"
                      :class="
                        isAppSelected('googleplay', app.id)
                          ? 'bg-info/10 border-info shadow-lg shadow-info/10'
                          : 'bg-strata-800 border-strata-700 hover:border-strata-600 hover:bg-strata-750'
                      "
                    >
                      <!-- App Icon -->
                      <div
                        class="w-14 h-14 rounded-xl bg-strata-700 flex items-center justify-center overflow-hidden shrink-0 transition-transform duration-200 group-hover:scale-105"
                      >
                        <img
                          v-if="!shouldShowFallback(app)"
                          :src="app.icon"
                          :alt="app.title"
                          class="w-full h-full object-cover"
                          @error="handleIconError(app.id)"
                        />
                        <div
                          v-else
                          class="w-full h-full flex items-center justify-center bg-gradient-to-br from-strata-600 to-strata-700"
                        >
                          <span class="text-xl font-bold text-muted">{{ app.title.charAt(0).toUpperCase() }}</span>
                        </div>
                      </div>

                      <!-- App Info -->
                      <div class="flex-1 min-w-0 text-left">
                        <div class="font-medium text-primary truncate">{{ app.title }}</div>
                        <div class="text-sm text-muted truncate">{{ app.developer }}</div>
                        <div class="flex items-center gap-2 mt-1">
                          <div class="flex items-center gap-1">
                            <Star :size="12" class="text-amber-400 fill-amber-400" />
                            <span class="text-xs text-secondary">{{ app.score.toFixed(1) }}</span>
                          </div>
                          <span class="text-xs text-subtle">•</span>
                          <span class="text-xs text-muted">{{ formatRatingsCount(app.ratings_count) }} installs</span>
                        </div>
                      </div>

                      <!-- Selection Indicator -->
                      <div
                        class="w-6 h-6 rounded-full shrink-0 flex items-center justify-center transition-all duration-200"
                        :class="
                          isAppSelected('googleplay', app.id)
                            ? 'bg-info'
                            : 'border-2 border-strata-600 group-hover:border-strata-500'
                        "
                      >
                        <Check
                          v-if="isAppSelected('googleplay', app.id)"
                          :size="14"
                          class="text-strata-900"
                        />
                      </div>
                    </button>
                  </div>
                </div>

                <!-- App Store Section -->
                <div v-if="sources.includes('appstore') && appStoreCandidates.length > 0">
                  <div class="flex items-center gap-2 mb-3">
                    <img :src="AppStoreIcon" alt="App Store" class="w-5 h-5" />
                    <h3 class="text-sm font-semibold text-secondary uppercase tracking-wide">
                      App Store
                    </h3>
                    <span class="text-xs text-muted">({{ appStoreCandidates.length }} found)</span>
                  </div>

                  <div class="grid gap-3">
                    <button
                      v-for="app in appStoreCandidates"
                      :key="app.id"
                      @click="selectApp('appstore', app.id)"
                      class="group flex items-center gap-4 p-4 rounded-xl border transition-all duration-200"
                      :class="
                        isAppSelected('appstore', app.id)
                          ? 'bg-info/10 border-info shadow-lg shadow-info/10'
                          : 'bg-strata-800 border-strata-700 hover:border-strata-600 hover:bg-strata-750'
                      "
                    >
                      <!-- App Icon -->
                      <div
                        class="w-14 h-14 rounded-xl bg-strata-700 flex items-center justify-center overflow-hidden shrink-0 transition-transform duration-200 group-hover:scale-105"
                      >
                        <img
                          v-if="!shouldShowFallback(app)"
                          :src="app.icon"
                          :alt="app.title"
                          class="w-full h-full object-cover"
                          @error="handleIconError(app.id)"
                        />
                        <div
                          v-else
                          class="w-full h-full flex items-center justify-center bg-gradient-to-br from-strata-600 to-strata-700"
                        >
                          <span class="text-xl font-bold text-muted">{{ app.title.charAt(0).toUpperCase() }}</span>
                        </div>
                      </div>

                      <!-- App Info -->
                      <div class="flex-1 min-w-0 text-left">
                        <div class="font-medium text-primary truncate">{{ app.title }}</div>
                        <div class="text-sm text-muted truncate">{{ app.developer }}</div>
                        <div class="flex items-center gap-2 mt-1">
                          <div class="flex items-center gap-1">
                            <Star :size="12" class="text-amber-400 fill-amber-400" />
                            <span class="text-xs text-secondary">{{ app.score.toFixed(1) }}</span>
                          </div>
                          <span class="text-xs text-subtle">•</span>
                          <span class="text-xs text-muted">{{ formatRatingsCount(app.ratings_count) }} ratings</span>
                        </div>
                      </div>

                      <!-- Selection Indicator -->
                      <div
                        class="w-6 h-6 rounded-full shrink-0 flex items-center justify-center transition-all duration-200"
                        :class="
                          isAppSelected('appstore', app.id)
                            ? 'bg-info'
                            : 'border-2 border-strata-600 group-hover:border-strata-500'
                        "
                      >
                        <Check
                          v-if="isAppSelected('appstore', app.id)"
                          :size="14"
                          class="text-strata-900"
                        />
                      </div>
                    </button>
                  </div>
                </div>

                <!-- Empty State -->
                <div
                  v-if="!isLoading && candidates.length === 0"
                  class="flex flex-col items-center justify-center py-12 text-center"
                >
                  <Search :size="48" class="text-muted mb-4" />
                  <p class="text-secondary font-medium">No apps found</p>
                  <p class="text-sm text-muted mt-1">Try a different search term</p>
                </div>
              </div>
            </Transition>

            <!-- Footer -->
            <div class="flex flex-col gap-4 px-6 py-4 border-t border-strata-700 bg-strata-800/50">
              <!-- Action Bar -->
              <div class="flex items-center justify-between pt-2 border-t border-strata-700/50">
                <p class="text-sm text-muted">
                  <span v-if="selectedCount > 0">
                    {{ selectedCount }} app{{ selectedCount > 1 ? 's' : '' }} selected
                  </span>
                  <span v-else>Select at least one app to continue</span>
                </p>

                <div class="flex items-center gap-3">
                  <button
                    @click="handleClose"
                    class="px-4 py-2 rounded-xl text-sm font-medium text-secondary hover:text-primary hover:bg-strata-700 transition-all"
                  >
                    Cancel
                  </button>
                  <button
                    @click="handleConfirm"
                    :disabled="!canConfirm"
                    class="px-5 py-2 rounded-xl text-sm font-medium transition-all"
                    :class="
                      canConfirm
                        ? 'bg-[var(--action-primary-bg)] hover:bg-[var(--action-primary-bg-hover)] text-[var(--action-primary-text)] shadow-lg shadow-black/20'
                        : 'bg-strata-700 text-subtle cursor-not-allowed'
                    "
                  >
                    Analyze Selected
                  </button>
                </div>
              </div>
            </div>
          </div>
        </Transition>
      </div>
    </Transition>
  </Teleport>
</template>
