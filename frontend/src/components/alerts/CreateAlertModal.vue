<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { X, Check, ChevronLeft, ChevronRight, ChevronDown, Clock, Hash } from 'lucide-vue-next'
import type { SearchMode } from '@/types/search'
import type { Alert, AlertCreate, AlertFilters, AlertUpdate } from '@/types/alert'
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'
import { useAuthStore } from '@/stores/auth'
import { mergeSubredditOptions, normalizeSubredditKey } from '@/services/subreddits'
import { buildUpgradePath } from '@/utils/billingAccess'
import {
  hasProPlanAccess,
  isBuilderPlanActive,
  isSupportedRealtimeInterval,
  PRO_REALTIME_INTERVAL_OPTIONS,
  type SupportedRealtimeIntervalMinutes,
} from '@/utils/planAccess'

const props = defineProps<{
  open: boolean
  mode: SearchMode
  query: string
  keywords: string[]
  sources: string[]
  subreddits?: string[]
  subredditOptions?: string[]
  alert?: Alert // When provided, modal operates in edit mode
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'create', alert: AlertCreate): void
  (e: 'update', alertId: string, payload: AlertUpdate): void
}>()

const authStore = useAuthStore()
const route = useRoute()
const router = useRouter()
const userTimeZone = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'

const isEditing = computed(() => !!props.alert)
const accountEmail = computed(() => authStore.userEmail || 'your account email')

// 3-step flow
const currentStep = ref(1)
const totalSteps = 3

// Alert state
const alertName = ref('')
const queryValue = ref('') // Editable in edit mode; read-only in create mode
const selectedSources = ref<string[]>([])
const frequency = ref<'daily' | 'weekly' | 'realtime'>('weekly')
const weekDay = ref<'monday' | 'tuesday' | 'wednesday' | 'thursday' | 'friday'>('monday')
const dailyTime = ref('09:00')
const weeklyTime = ref('09:00')
const realtimeInterval = ref<SupportedRealtimeIntervalMinutes>(60)
const emailEnabled = ref(true)

// Filters (Step 1)
const selectedSubreddits = ref<string[]>([])
const minEngagement = ref(1)

// Subreddit dropdown
const subredditSearch = ref('')
const subredditDropdownOpen = ref(false)
const subredditButtonRef = ref<HTMLElement | null>(null)
const subredditPopupPos = ref({ top: 0, left: 0, maxHeight: 420 })

// Dropdown states
const dayDropdownOpen = ref(false)
const dayButtonRef = ref<HTMLElement | null>(null)
const dayPopupPos = ref({ top: 0, left: 0 })

// Time picker
const dailyTimePickerOpen = ref(false)
const weeklyTimePickerOpen = ref(false)
const dailyTimeButtonRef = ref<HTMLElement | null>(null)
const weeklyTimeButtonRef = ref<HTMLElement | null>(null)
const dailyTimePopupPos = ref({ top: 0, left: 0 })
const weeklyTimePopupPos = ref({ top: 0, left: 0 })

// Sources
const availableSources = [
  { id: 'reddit', name: 'Reddit', icon: RedditIcon, iconType: 'image' as const },
  { id: 'hackernews', name: 'Hacker News', icon: 'hn', iconType: 'svg' as const },
  { id: 'producthunt', name: 'Product Hunt', icon: ProductHuntIcon, iconType: 'image' as const },
]

// Days (Monday - Friday only)
const weekDays = [
  { value: 'monday', label: 'Monday' },
  { value: 'tuesday', label: 'Tuesday' },
  { value: 'wednesday', label: 'Wednesday' },
  { value: 'thursday', label: 'Thursday' },
  { value: 'friday', label: 'Friday' },
]

const realtimeIntervals = PRO_REALTIME_INTERVAL_OPTIONS

// Subreddit dropdown helpers (scale to large lists)
const MAX_VISIBLE_DEFAULT = 80
const MAX_VISIBLE_SEARCH = 200

const allSubredditOptions = computed(() => {
  const options = props.subredditOptions ?? []
  return mergeSubredditOptions(selectedSubreddits.value, options)
})
const normalizedSubredditSearch = computed(() => subredditSearch.value.trim().toLowerCase())
const typedSubredditPreview = computed(() => normalizeSubredditKey(subredditSearch.value))
const subredditInputHint = computed(() => {
  if (!typedSubredditPreview.value) {
    return 'Type any subreddit and press Enter to add it.'
  }
  return `Press Enter to add r/${typedSubredditPreview.value}.`
})

const filteredSubreddits = computed(() => {
  const query = normalizedSubredditSearch.value
  if (!query) return allSubredditOptions.value
  return allSubredditOptions.value.filter((sub) => sub.toLowerCase().includes(query))
})

const visibleSubreddits = computed(() => {
  const limit = normalizedSubredditSearch.value ? MAX_VISIBLE_SEARCH : MAX_VISIBLE_DEFAULT
  return filteredSubreddits.value.slice(0, limit)
})

const isSubredditListTruncated = computed(
  () => visibleSubreddits.value.length < filteredSubreddits.value.length,
)

const subredditButtonText = computed(() => {
  if (selectedSubreddits.value.length === 0) return 'All Subreddits'
  if (selectedSubreddits.value.length === 1) return `r/${selectedSubreddits.value[0]}`
  return `${selectedSubreddits.value.length} Subreddits`
})

const hourOptions = Array.from({ length: 24 }, (_, i) => String(i).padStart(2, '0'))
const minuteOptions = Array.from({ length: 12 }, (_, i) => String(i * 5).padStart(2, '0'))

const parseTime = (value: string) => {
  const parts = value.split(':')
  const h = Number(parts[0])
  const m = Number(parts[1] ?? '0')
  const hour24 = Number.isFinite(h) ? h : 9
  const minute = Number.isFinite(m) ? m : 0
  const snappedMinute = Math.floor(minute / 5) * 5
  const normalizedMinute = snappedMinute >= 60 ? 55 : snappedMinute
  return { hour24, minute: normalizedMinute }
}

const formatTimeDisplay = (value: string) => {
  const { hour24, minute } = parseTime(value)
  return `${String(hour24).padStart(2, '0')}:${String(minute).padStart(2, '0')}`
}

const buildTimeValue = (base: string, updates: Partial<{ hour24: number; minute: number }>) => {
  const parsed = parseTime(base)
  const hour24 = updates.hour24 ?? parsed.hour24
  const minute = updates.minute ?? parsed.minute
  return `${String(hour24).padStart(2, '0')}:${String(minute).padStart(2, '0')}`
}

const dailyTimeParts = computed(() => parseTime(dailyTime.value))
const weeklyTimeParts = computed(() => parseTime(weeklyTime.value))
const hasRealtimeAccess = computed(() => hasProPlanAccess(authStore.appUser))
const showBuilderRealtimeLock = computed(() => isBuilderPlanActive(authStore.appUser))
const realtimeUpgradePath = computed(() =>
  buildUpgradePath({
    nextPath: route.fullPath,
    plan: 'pro',
    reason: 'feature_not_available',
    intent: 'alerts',
  }),
)
const requiresRealtimeUpgrade = computed(
  () => frequency.value === 'realtime' && !hasRealtimeAccess.value,
)
const realtimeUpgradeCopy = computed(() => {
  if (showBuilderRealtimeLock.value) {
    return 'Real-time alerts are part of Pro.'
  }
  return 'Real-time alerts unlock on Pro.'
})
const realtimeSummaryLabel = computed(
  () =>
    realtimeIntervals.find((interval) => interval.value === realtimeInterval.value)?.shortLabel ?? '1 hour',
)

// Watch for modal open
watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      currentStep.value = 1
      dayDropdownOpen.value = false
      subredditDropdownOpen.value = false
      subredditSearch.value = ''

      if (props.alert) {
        // Edit mode — pre-fill from existing alert
        alertName.value = props.alert.name
        queryValue.value = props.alert.query
        selectedSources.value = [...props.alert.sources]
        frequency.value = props.alert.frequency
        emailEnabled.value = true
        dailyTime.value = props.alert.schedule_time || '09:00'
        weeklyTime.value = props.alert.schedule_time || '09:00'
        if (
          props.alert.schedule_day &&
          weekDays.some((day) => day.value === props.alert?.schedule_day)
        ) {
          weekDay.value = props.alert.schedule_day
        }
        realtimeInterval.value = isSupportedRealtimeInterval(props.alert.schedule_interval_minutes)
          ? props.alert.schedule_interval_minutes
          : 60
        selectedSubreddits.value = props.alert.filters?.subreddits
          ? [...props.alert.filters.subreddits]
          : []
        minEngagement.value = Math.max(props.alert.filters?.min_engagement ?? 1, 1)
        dailyTime.value = dailyTime.value || '09:00'
        weeklyTime.value = weeklyTime.value || '09:00'
      } else {
        // Create mode — initialise from search context
        const defaultQuery =
          props.mode === 'keyword' && props.keywords?.length
            ? props.keywords.join('; ')
            : props.query || ''
        alertName.value = defaultQuery || ''
        queryValue.value = defaultQuery || ''
        selectedSources.value = props.sources ? [...props.sources] : []
        frequency.value = 'weekly'
        weekDay.value = 'monday'
        dailyTime.value = '09:00'
        weeklyTime.value = '09:00'
        emailEnabled.value = true
        selectedSubreddits.value = props.subreddits ? [...props.subreddits] : []
        minEngagement.value = 1
        realtimeInterval.value = 60
      }
    }
  },
)

watch(selectedSources, (sources) => {
  if (!sources.includes('reddit')) {
    subredditDropdownOpen.value = false
  }
})

// Step validation
const canProceed = computed(() => {
  if (currentStep.value === 1)
    return alertName.value.trim() !== '' && selectedSources.value.length > 0
  if (currentStep.value === 2) return emailEnabled.value
  return true
})

// Subreddit dropdown
const toggleSubredditDropdown = () => {
  if (!subredditButtonRef.value) return
  if (!subredditDropdownOpen.value) {
    const rect = subredditButtonRef.value.getBoundingClientRect()
    const maxHeight = Math.min(420, window.innerHeight - rect.bottom - 24)
    subredditPopupPos.value = {
      top: rect.bottom + 8,
      left: rect.left,
      maxHeight,
    }
  }
  subredditDropdownOpen.value = !subredditDropdownOpen.value
  dayDropdownOpen.value = false
  dailyTimePickerOpen.value = false
  weeklyTimePickerOpen.value = false
}

const toggleSubreddit = (subreddit: string) => {
  if (subreddit === '') {
    selectedSubreddits.value = []
    subredditSearch.value = ''
    return
  }
  const subredditKey = normalizeSubredditKey(subreddit)
  const index = selectedSubreddits.value.findIndex(
    (selected) => normalizeSubredditKey(selected) === subredditKey,
  )
  if (index > -1) {
    selectedSubreddits.value.splice(index, 1)
  } else {
    selectedSubreddits.value.push(subreddit.replace(/^r\//i, '').trim())
  }
}

const isSubredditSelected = (subreddit: string) => {
  if (subreddit === '') return selectedSubreddits.value.length === 0
  const subredditKey = normalizeSubredditKey(subreddit)
  return selectedSubreddits.value.some((selected) => normalizeSubredditKey(selected) === subredditKey)
}

const addTypedSubreddit = () => {
  const normalized = normalizeSubredditKey(subredditSearch.value)
  if (!normalized) return
  if (!selectedSubreddits.value.some((selected) => normalizeSubredditKey(selected) === normalized)) {
    selectedSubreddits.value.push(normalized)
  }
  subredditSearch.value = ''
}

// Day dropdown
const toggleDayDropdown = () => {
  if (!dayButtonRef.value) return
  if (!dayDropdownOpen.value) {
    const rect = dayButtonRef.value.getBoundingClientRect()
    dayPopupPos.value = {
      top: rect.bottom + 8,
      left: rect.left,
    }
  }
  dayDropdownOpen.value = !dayDropdownOpen.value
  subredditDropdownOpen.value = false
  dailyTimePickerOpen.value = false
  weeklyTimePickerOpen.value = false
}

const selectDay = (day: (typeof weekDays)[number]['value']) => {
  weekDay.value = day
  dayDropdownOpen.value = false
}

const toggleTimePicker = (mode: 'daily' | 'weekly') => {
  const refEl = mode === 'daily' ? dailyTimeButtonRef.value : weeklyTimeButtonRef.value
  if (!refEl) return
  const isOpen = mode === 'daily' ? dailyTimePickerOpen.value : weeklyTimePickerOpen.value
  if (!isOpen) {
    const rect = refEl.getBoundingClientRect()
    const popupPos = {
      top: rect.bottom + 8,
      left: rect.left,
    }
    if (mode === 'daily') {
      dailyTimePopupPos.value = popupPos
    } else {
      weeklyTimePopupPos.value = popupPos
    }
  }
  if (mode === 'daily') {
    dailyTimePickerOpen.value = !dailyTimePickerOpen.value
    weeklyTimePickerOpen.value = false
  } else {
    weeklyTimePickerOpen.value = !weeklyTimePickerOpen.value
    dailyTimePickerOpen.value = false
  }
  subredditDropdownOpen.value = false
  dayDropdownOpen.value = false
}

const setTimePart = (
  mode: 'daily' | 'weekly',
  updates: Partial<{ hour24: number; minute: number }>,
) => {
  if (mode === 'daily') {
    dailyTime.value = buildTimeValue(dailyTime.value, updates)
  } else {
    weeklyTime.value = buildTimeValue(weeklyTime.value, updates)
  }
}

const setTimeNow = (mode: 'daily' | 'weekly') => {
  const now = new Date()
  const minute = Math.floor(now.getMinutes() / 5) * 5
  const value = `${String(now.getHours()).padStart(2, '0')}:${String(minute).padStart(2, '0')}`
  if (mode === 'daily') {
    dailyTime.value = value
  } else {
    weeklyTime.value = value
  }
}

const handleModalClick = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (!target.closest('.dropdown-subreddits')) {
    subredditDropdownOpen.value = false
  }
  if (!target.closest('.dropdown-day')) {
    dayDropdownOpen.value = false
  }
  if (!target.closest('.dropdown-time-picker')) {
    dailyTimePickerOpen.value = false
    weeklyTimePickerOpen.value = false
  }
}

// Click outside handler
const handleClickOutside = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (
    !target.closest('.dropdown-day') &&
    !target.closest('.dropdown-subreddits') &&
    !target.closest('.dropdown-time-picker')
  ) {
    dayDropdownOpen.value = false
    subredditDropdownOpen.value = false
    dailyTimePickerOpen.value = false
    weeklyTimePickerOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})

// Navigation
function nextStep() {
  if (currentStep.value < totalSteps) {
    currentStep.value++
  }
}

function prevStep() {
  if (currentStep.value > 1) {
    currentStep.value--
  }
}

function toggleSource(sourceId: string) {
  const index = selectedSources.value.indexOf(sourceId)
  if (index > -1) {
    selectedSources.value.splice(index, 1)
  } else {
    selectedSources.value.push(sourceId)
  }
}

function selectFrequency(nextFrequency: 'daily' | 'weekly' | 'realtime') {
  if (nextFrequency === 'realtime' && !hasRealtimeAccess.value) return
  frequency.value = nextFrequency
}

async function handleRealtimeUpgrade() {
  emit('close')
  await router.push(realtimeUpgradePath.value)
}

function submitAlert() {
  const filters: AlertFilters = {}
  if (selectedSubreddits.value.length > 0) filters.subreddits = selectedSubreddits.value
  filters.min_engagement = Math.max(minEngagement.value, 1)
  if (frequency.value === 'daily') {
    filters.time_range = 'day'
  } else if (frequency.value === 'weekly') {
    filters.time_range = 'week'
  } else if (frequency.value === 'realtime') {
    filters.time_range = 'day'
  }
  const scheduleTime =
    frequency.value === 'daily'
      ? dailyTime.value
      : frequency.value === 'weekly'
        ? weeklyTime.value
        : undefined
  const scheduleDay = frequency.value === 'weekly' ? weekDay.value : undefined
  const keywordQuery =
    props.mode === 'keyword' && props.keywords?.length ? props.keywords.join('; ') : undefined

  if (isEditing.value) {
    emit('update', props.alert!.id, {
      name: alertName.value,
      query: queryValue.value,
      sources: selectedSources.value,
      frequency: frequency.value,
      schedule_time: scheduleTime,
      schedule_day: scheduleDay,
      schedule_interval_minutes:
        frequency.value === 'realtime' ? realtimeInterval.value : undefined,
      timezone: userTimeZone,
      filters,
      email_enabled: true,
      telegram_enabled: false,
      whatsapp_enabled: false,
      slack_enabled: false,
      discord_enabled: false,
    })
  } else {
    emit('create', {
      name: alertName.value || props.query || 'My Alert',
      query: keywordQuery || queryValue.value || props.query || alertName.value,
      sources: selectedSources.value,
      mode: props.mode,
      frequency: frequency.value,
      schedule_time: scheduleTime,
      schedule_day: scheduleDay,
      schedule_interval_minutes:
        frequency.value === 'realtime' ? realtimeInterval.value : undefined,
      filters,
      email_enabled: true,
      telegram_enabled: false,
      whatsapp_enabled: false,
      slack_enabled: false,
      discord_enabled: false,
      timezone: userTimeZone,
    })
  }
  emit('close')
}

async function handleFinalAction() {
  if (requiresRealtimeUpgrade.value) {
    await handleRealtimeUpgrade()
    return
  }
  submitAlert()
}

const selectedDayLabel = computed(
  () => weekDays.find((d) => d.value === weekDay.value)?.label || 'Monday',
)
</script>

<template>
  <Teleport to="body">
    <!-- Backdrop -->
    <Transition
      enter-active-class="transition-opacity duration-200"
      leave-active-class="transition-opacity duration-150"
      enter-from-class="opacity-0"
      leave-to-class="opacity-0"
    >
      <div
        v-if="open"
        class="fixed inset-0 bg-black/60 backdrop-blur-sm z-[70]"
        @click="emit('close')"
      />
    </Transition>

    <!-- Modal -->
    <Transition
      enter-active-class="transition-all duration-300 ease-out"
      leave-active-class="transition-all duration-200 ease-in"
      enter-from-class="opacity-0 scale-95"
      leave-to-class="opacity-0 scale-95"
    >
      <div v-if="open" class="fixed inset-0 z-[80] flex items-center justify-center p-4">
        <div
          class="w-full max-w-xl flex-col rounded-2xl border border-strata-800 bg-surface shadow-2xl shadow-black/30"
          @click.stop="handleModalClick"
        >
          <!-- Header -->
          <div class="px-6 pt-6 pb-4 border-b border-strata-800">
            <div class="flex items-center justify-between mb-6">
              <h2 class="text-lg font-semibold text-primary">
                {{ isEditing ? 'Edit Alert' : 'Create Alert' }}
              </h2>
              <button
                @click="emit('close')"
                class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center text-tertiary hover:text-primary transition-colors"
              >
                <X :size="16" />
              </button>
            </div>

            <!-- Progress Indicator -->
            <div class="flex items-center justify-center gap-2">
              <div v-for="i in totalSteps" :key="i" class="flex items-center">
                <div
                  class="w-2 h-2 rounded-full transition-all"
                  :class="
                    i === currentStep
                      ? 'bg-info w-8'
                      : i < currentStep
                        ? 'bg-info'
                        : 'bg-strata-700'
                  "
                />
                <div v-if="i < totalSteps" class="w-8 h-px bg-strata-700 mx-1" />
              </div>
            </div>
          </div>

          <!-- Content -->
          <div class="px-6 py-6 overflow-y-auto max-h-[60vh]">
            <!-- Step 1: Name & Sources -->
            <div v-if="currentStep === 1" class="space-y-5">
              <div>
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Alert Name</label
                >
                <input
                  v-model="alertName"
                  type="text"
                  :placeholder="query"
                  class="input-base text-sm"
                />
              </div>

              <!-- Query / Tracking -->
              <div>
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Tracking</label
                >

                <!-- Edit mode: editable textarea -->
                <textarea
                  v-if="isEditing"
                  v-model="queryValue"
                  rows="2"
                  placeholder="Keywords separated by semicolons…"
                  class="textarea-base text-sm"
                />

                <!-- Create mode: read-only display -->
                <template v-else>
                  <div
                    v-if="mode === 'keyword'"
                    class="min-h-[44px] px-3 py-2 bg-strata-850 border border-strata-800 rounded-lg flex flex-wrap gap-2 items-center"
                  >
                    <span
                      v-for="(keyword, index) in keywords"
                      :key="index"
                      class="inline-flex items-center px-2.5 py-1 bg-strata-800 border border-strata-700 text-tertiary text-xs font-medium rounded-md"
                    >
                      {{ keyword }}
                    </span>
                  </div>
                  <div
                    v-else
                    class="px-3 py-2.5 bg-strata-850 border border-strata-800 rounded-lg text-sm text-tertiary"
                  >
                    "{{ query }}"
                  </div>
                </template>
              </div>

              <div>
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Sources</label
                >
                <div class="space-y-1.5">
                  <button
                    v-for="source in availableSources"
                    :key="source.id"
                    @click="toggleSource(source.id)"
                    class="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-strata-800 transition-colors group"
                  >
                    <div class="w-5 h-5 flex-shrink-0 flex items-center justify-center">
                      <img
                        v-if="source.iconType === 'image'"
                        :src="source.icon"
                        :alt="source.name"
                        class="w-5 h-5 object-contain"
                      />
                      <svg
                        v-else
                        viewBox="0 0 24 24"
                        class="w-5 h-5 text-[#FF6600]"
                        fill="currentColor"
                      >
                        <path
                          d="M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"
                        />
                      </svg>
                    </div>
                    <span
                      class="flex-1 text-sm font-medium text-secondary group-hover:text-primary text-left"
                      >{{ source.name }}</span
                    >
                    <div class="w-5 h-5 flex-shrink-0 flex items-center justify-center">
                      <div
                        v-if="selectedSources.includes(source.id)"
                        class="w-5 h-5 rounded-md bg-info flex items-center justify-center"
                      >
                        <Check :size="14" class="text-primary" />
                      </div>
                      <div v-else class="w-5 h-5 rounded-md border-2 border-strata-600" />
                    </div>
                  </button>
                </div>
              </div>

              <!-- Subreddit filter (only shown when Reddit is selected) -->
              <div v-if="selectedSources.includes('reddit')">
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Subreddits</label
                >
                <div class="relative dropdown-subreddits">
                  <button
                    ref="subredditButtonRef"
                    @click.stop="toggleSubredditDropdown"
                    class="w-full flex items-center gap-2 px-3 py-2.5 bg-strata-800 border border-strata-700 rounded-lg hover:border-strata-600 transition-colors text-left"
                  >
                    <Hash :size="16" class="text-tertiary flex-shrink-0" />
                    <span class="flex-1 text-sm font-medium text-primary">{{
                      subredditButtonText
                    }}</span>
                    <ChevronDown :size="14" class="text-tertiary flex-shrink-0" />
                  </button>

                  <Teleport to="body">
                    <div
                      v-if="subredditDropdownOpen"
                      class="dropdown-subreddits fixed w-80 bg-elevated border border-strata-700 rounded-2xl shadow-2xl overflow-hidden z-[110] flex flex-col"
                      :style="{
                        top: `${subredditPopupPos.top}px`,
                        left: `${subredditPopupPos.left}px`,
                        maxHeight: `${subredditPopupPos.maxHeight}px`,
                      }"
                    >
                      <div class="p-3">
                        <input
                          v-model="subredditSearch"
                          type="text"
                          placeholder="Search subreddits..."
                          class="input-base text-sm focus-ring-brand"
                          @click.stop
                          @keydown.enter.prevent.stop="addTypedSubreddit"
                        />
                        <p class="px-1 pt-2 text-xs text-tertiary">
                          {{ subredditInputHint }}
                        </p>
                      </div>

                      <div class="flex-1 min-h-0 overflow-y-auto p-2 scrollbar-hide">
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
                          v-for="subreddit in visibleSubreddits"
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

                        <div
                          v-if="isSubredditListTruncated"
                          class="px-4 pt-2 pb-3 text-xs text-tertiary"
                        >
                          Showing first {{ visibleSubreddits.length }} of
                          {{ filteredSubreddits.length }} · Type to narrow
                        </div>
                      </div>
                    </div>
                  </Teleport>
                </div>
                <p class="text-xs text-tertiary mt-1">
                  Search and select the communities to monitor
                </p>
              </div>
            </div>

            <!-- Step 2: Delivery -->
            <div v-if="currentStep === 2" class="space-y-5">
              <div class="space-y-3">
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Delivery</label
                >
                <div class="rounded-xl border border-strata-800 bg-strata-850/60 p-4">
                  <div class="flex items-start gap-3">
                    <div
                      class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-strata-700 bg-strata-900 text-primary"
                    >
                      <svg
                        viewBox="0 0 24 24"
                        class="h-4 w-4"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <rect x="2" y="4" width="20" height="16" rx="2" />
                        <path d="m2 7 10 6 10-6" />
                      </svg>
                    </div>

                    <div class="min-w-0 space-y-1">
                      <p class="text-sm font-medium text-primary">Email</p>
                      <p class="text-sm leading-6 text-secondary">
                        Alert results will be sent to
                        <span class="font-medium text-primary">{{ accountEmail }}</span>.
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              <div class="rounded-xl border border-strata-800 bg-surface px-4 py-4">
                <p class="text-sm font-medium text-primary">More connectors are coming soon</p>
                <p class="mt-1 text-sm leading-6 text-secondary">
                  Slack, Discord, and Telegram are not part of the launch build yet.
                </p>
              </div>
            </div>

            <!-- Step 3: Schedule -->
            <div v-if="currentStep === 3" class="space-y-5">
              <div>
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Frequency</label
                >
                <div class="flex gap-2">
                  <button
                    @click="selectFrequency('weekly')"
                    class="flex-1 px-3 py-2.5 rounded-lg border text-sm font-medium transition-all"
                    :class="
                      frequency === 'weekly'
                        ? 'border-info-muted bg-info-900/20 text-info-100'
                        : 'border-strata-700 bg-strata-800 hover:border-strata-600'
                    "
                  >
                    Weekly
                  </button>
                  <button
                    @click="selectFrequency('daily')"
                    class="flex-1 px-3 py-2.5 rounded-lg border text-sm font-medium transition-all"
                    :class="
                      frequency === 'daily'
                        ? 'border-info-muted bg-info-900/20 text-info-100'
                        : 'border-strata-700 bg-strata-800 hover:border-strata-600'
                    "
                  >
                    Daily
                  </button>
                  <button
                    @click="selectFrequency('realtime')"
                    :disabled="!hasRealtimeAccess"
                    class="flex-1 px-3 py-2.5 rounded-lg border text-sm font-medium transition-all"
                    :class="
                      !hasRealtimeAccess
                        ? frequency === 'realtime'
                          ? 'border-info-muted bg-info-900/20 text-info-100 opacity-80 cursor-not-allowed'
                          : 'border-strata-700 bg-strata-850 text-muted opacity-65 cursor-not-allowed'
                        : frequency === 'realtime'
                          ? 'border-info-muted bg-info-900/20 text-info-100'
                          : 'border-strata-700 bg-strata-800 hover:border-strata-600'
                    "
                  >
                    <span>Real-time</span>
                    <span
                      v-if="!hasRealtimeAccess"
                      class="ml-2 rounded-full border border-strata-600 px-1.5 py-0.5 text-[10px] uppercase tracking-[0.14em] text-tertiary"
                    >
                      Pro
                    </span>
                  </button>
                </div>
                <div
                  v-if="!hasRealtimeAccess"
                  class="mt-3 rounded-xl border border-strata-800 bg-strata-850/60 px-4 py-3 text-sm text-secondary"
                >
                  <span>{{ realtimeUpgradeCopy }}</span>
                  <RouterLink
                    :to="realtimeUpgradePath"
                    class="ml-1 font-medium text-primary underline decoration-strata-600 underline-offset-4 hover:decoration-primary"
                  >
                    Upgrade to Pro
                  </RouterLink>
                  <span class="text-tertiary"> to run alerts every hour, 3 hours, 5 hours, or 7 hours.</span>
                </div>
              </div>

              <!-- Weekly: Day + Time Selection -->
              <div v-if="frequency === 'weekly'" class="grid grid-cols-1 gap-4 md:grid-cols-2">
                <div>
                  <label class="block text-xs font-medium uppercase tracking-wide mb-2">Day</label>
                  <div class="relative dropdown-day">
                    <button
                      ref="dayButtonRef"
                      @click.stop="toggleDayDropdown"
                      class="w-full flex items-center gap-3 px-3 py-2.5 bg-strata-800 border border-strata-700 rounded-lg hover:border-strata-600 transition-colors text-left"
                    >
                      <span class="flex-1 text-sm font-medium text-primary">{{
                        selectedDayLabel
                      }}</span>
                      <ChevronDown :size="14" class="text-tertiary flex-shrink-0" />
                    </button>

                    <!-- Day Dropdown -->
                    <Teleport to="body">
                      <div
                        v-if="dayDropdownOpen"
                        class="dropdown-day fixed w-56 bg-elevated border border-strata-700 rounded-2xl shadow-2xl overflow-hidden z-[110]"
                        :style="{ top: `${dayPopupPos.top}px`, left: `${dayPopupPos.left}px` }"
                      >
                        <div class="p-2">
                          <button
                            v-for="day in weekDays"
                            :key="day.value"
                            @click.stop="selectDay(day.value)"
                            class="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary text-secondary"
                          >
                            <span class="text-sm flex-1 font-medium">{{ day.label }}</span>
                            <Check
                              v-if="weekDay === day.value"
                              :size="16"
                              class="text-info flex-shrink-0"
                            />
                          </button>
                        </div>
                      </div>
                    </Teleport>
                  </div>
                </div>

                <div>
                  <label class="block text-xs font-medium uppercase tracking-wide mb-2">Time</label>
                  <div class="relative dropdown-time-picker">
                    <button
                      ref="weeklyTimeButtonRef"
                      @click.stop="toggleTimePicker('weekly')"
                      class="w-full flex items-center gap-2 px-3 py-2.5 bg-strata-800 border border-strata-700 rounded-lg hover:border-strata-600 transition-colors text-left"
                    >
                      <Clock :size="16" class="text-tertiary flex-shrink-0" />
                      <span class="flex-1 text-sm font-medium text-primary">{{
                        formatTimeDisplay(weeklyTime)
                      }}</span>
                      <ChevronDown :size="14" class="text-tertiary flex-shrink-0" />
                    </button>

                    <Teleport to="body">
                      <div
                        v-if="weeklyTimePickerOpen"
                        class="dropdown-time-picker fixed w-[18rem] bg-elevated border border-strata-700 rounded-2xl shadow-2xl overflow-hidden z-[120]"
                        :style="{
                          top: `${weeklyTimePopupPos.top}px`,
                          left: `${weeklyTimePopupPos.left}px`,
                        }"
                      >
                        <div class="px-4 py-3 border-b border-strata-800">
                          <div class="text-[11px] uppercase tracking-wide text-tertiary">
                            Selected time
                          </div>
                          <div class="text-lg font-semibold text-primary">
                            {{ formatTimeDisplay(weeklyTime) }}
                          </div>
                        </div>
                        <div class="grid grid-cols-3 gap-3 p-3">
                          <div>
                            <div class="text-[11px] uppercase text-tertiary mb-2">Hour</div>
                            <div class="max-h-36 overflow-y-auto space-y-1 scrollbar-hide">
                              <button
                                v-for="hour in hourOptions"
                                :key="hour"
                                @click.stop="setTimePart('weekly', { hour24: Number(hour) })"
                                class="w-full px-3 py-1.5 rounded-lg text-sm font-medium transition-colors"
                                :class="
                                  weeklyTimeParts.hour24 === Number(hour)
                                    ? 'bg-info/15 text-info border border-info/30'
                                    : 'text-secondary hover:bg-strata-800'
                                "
                              >
                                {{ hour }}
                              </button>
                            </div>
                          </div>
                          <div>
                            <div class="text-[11px] uppercase text-tertiary mb-2">Minute</div>
                            <div class="max-h-36 overflow-y-auto space-y-1 scrollbar-hide">
                              <button
                                v-for="minute in minuteOptions"
                                :key="minute"
                                @click.stop="setTimePart('weekly', { minute: Number(minute) })"
                                class="w-full px-3 py-1.5 rounded-lg text-sm font-medium transition-colors"
                                :class="
                                  weeklyTimeParts.minute === Number(minute)
                                    ? 'bg-info/15 text-info border border-info/30'
                                    : 'text-secondary hover:bg-strata-800'
                                "
                              >
                                {{ minute }}
                              </button>
                            </div>
                          </div>
                        </div>
                        <div
                          class="px-3 py-3 border-t border-strata-800 flex items-center justify-between"
                        >
                          <button
                            @click.stop="setTimeNow('weekly')"
                            class="text-xs font-medium text-secondary hover:text-primary transition-colors"
                          >
                            Set to now
                          </button>
                          <button
                            @click.stop="weeklyTimePickerOpen = false"
                            class="text-xs font-medium text-info hover:text-info/80 transition-colors"
                          >
                            Done
                          </button>
                        </div>
                      </div>
                    </Teleport>
                  </div>
                  <p class="text-xs text-tertiary mt-1">Local time · {{ userTimeZone }}</p>
                </div>
              </div>

              <!-- Daily: Time Selection -->
              <div v-if="frequency === 'daily'">
                <label class="block text-xs font-medium uppercase tracking-wide mb-2">Time</label>
                <div class="relative dropdown-time-picker">
                  <button
                    ref="dailyTimeButtonRef"
                    @click.stop="toggleTimePicker('daily')"
                    class="w-full flex items-center gap-2 px-3 py-2.5 bg-strata-800 border border-strata-700 rounded-lg hover:border-strata-600 transition-colors text-left"
                  >
                    <Clock :size="16" class="text-tertiary flex-shrink-0" />
                    <span class="flex-1 text-sm font-medium text-primary">{{
                      formatTimeDisplay(dailyTime)
                    }}</span>
                    <ChevronDown :size="14" class="text-tertiary flex-shrink-0" />
                  </button>

                  <Teleport to="body">
                    <div
                      v-if="dailyTimePickerOpen"
                      class="dropdown-time-picker fixed w-[18rem] bg-elevated border border-strata-700 rounded-2xl shadow-2xl overflow-hidden z-[120]"
                      :style="{
                        top: `${dailyTimePopupPos.top}px`,
                        left: `${dailyTimePopupPos.left}px`,
                      }"
                    >
                      <div class="px-4 py-3 border-b border-strata-800">
                        <div class="text-[11px] uppercase tracking-wide text-tertiary">
                          Selected time
                        </div>
                        <div class="text-lg font-semibold text-primary">
                          {{ formatTimeDisplay(dailyTime) }}
                        </div>
                      </div>
                      <div class="grid grid-cols-2 gap-3 p-3">
                        <div>
                          <div class="text-[11px] uppercase text-tertiary mb-2">Hour</div>
                          <div class="max-h-36 overflow-y-auto space-y-1 scrollbar-hide">
                            <button
                              v-for="hour in hourOptions"
                              :key="hour"
                              @click.stop="setTimePart('daily', { hour24: Number(hour) })"
                              class="w-full px-3 py-1.5 rounded-lg text-sm font-medium transition-colors"
                              :class="
                                dailyTimeParts.hour24 === Number(hour)
                                  ? 'bg-info/15 text-info border border-info/30'
                                  : 'text-secondary hover:bg-strata-800'
                              "
                            >
                              {{ hour }}
                            </button>
                          </div>
                        </div>
                        <div>
                          <div class="text-[11px] uppercase text-tertiary mb-2">Minute</div>
                          <div class="max-h-36 overflow-y-auto space-y-1 scrollbar-hide">
                            <button
                              v-for="minute in minuteOptions"
                              :key="minute"
                              @click.stop="setTimePart('daily', { minute: Number(minute) })"
                              class="w-full px-3 py-1.5 rounded-lg text-sm font-medium transition-colors"
                              :class="
                                dailyTimeParts.minute === Number(minute)
                                  ? 'bg-info/15 text-info border border-info/30'
                                  : 'text-secondary hover:bg-strata-800'
                              "
                            >
                              {{ minute }}
                            </button>
                          </div>
                        </div>
                      </div>
                      <div
                        class="px-3 py-3 border-t border-strata-800 flex items-center justify-between"
                      >
                        <button
                          @click.stop="setTimeNow('daily')"
                          class="text-xs font-medium text-secondary hover:text-primary transition-colors"
                        >
                          Set to now
                        </button>
                        <button
                          @click.stop="dailyTimePickerOpen = false"
                          class="text-xs font-medium text-info hover:text-info/80 transition-colors"
                        >
                          Done
                        </button>
                      </div>
                    </div>
                  </Teleport>
                </div>
                <p class="text-xs text-tertiary mt-1">Local time · {{ userTimeZone }}</p>
              </div>

              <!-- Realtime: Interval Selection -->
              <div v-if="frequency === 'realtime'">
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Interval</label
                >
                <div class="grid grid-cols-2 gap-2">
                  <button
                    v-for="interval in realtimeIntervals"
                    :key="interval.value"
                    @click="realtimeInterval = interval.value as any"
                    :disabled="!hasRealtimeAccess"
                    class="px-3 py-2.5 rounded-lg border text-sm font-medium transition-all text-left"
                    :class="
                      !hasRealtimeAccess
                        ? realtimeInterval === interval.value
                          ? 'border-info-muted bg-info-900/20 text-info-100 opacity-80 cursor-not-allowed'
                          : 'border-strata-700 bg-strata-850 text-muted opacity-65 cursor-not-allowed'
                        : realtimeInterval === interval.value
                          ? 'border-info-muted bg-info-900/20 text-info-100'
                          : 'border-strata-700 bg-strata-800 hover:border-strata-600'
                    "
                  >
                    {{ interval.label }}
                  </button>
                </div>
                <p class="text-xs text-tertiary mt-1">
                  <template v-if="hasRealtimeAccess">
                    Checks every {{ realtimeSummaryLabel }} until stopped.
                  </template>
                  <template v-else>
                    Upgrade to Pro to use hourly alert monitoring.
                  </template>
                </p>
              </div>
            </div>
          </div>

          <!-- Footer -->
          <div class="px-6 py-4 border-t border-strata-800 flex items-center justify-between">
            <button
              v-if="currentStep > 1"
              @click="prevStep"
              class="inline-flex rounded-lg items-center gap-1.5 px-4 py-2 text-sm font-medium text-secondary hover:bg-strata-700 transition-colors"
            >
              <ChevronLeft :size="16" />
              Back
            </button>
            <div v-else></div>

            <div class="flex items-center gap-2">
              <button
                @click="emit('close')"
                class="px-4 py-2 text-sm rounded-lg font-medium text-secondary hover:bg-strata-700 transition-colors"
              >
                Cancel
              </button>

              <button
                v-if="currentStep < totalSteps"
                @click="nextStep"
                :disabled="!canProceed"
                class="inline-flex items-center gap-1.5 rounded-lg bg-[var(--action-primary-bg)] px-4 py-2 text-sm font-medium text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)] disabled:bg-[var(--action-primary-bg-disabled)] disabled:cursor-not-allowed disabled:text-[var(--action-primary-text)]"
              >
                Continue
                <ChevronRight :size="16" />
              </button>

              <button
                v-else
                @click="handleFinalAction"
                class="inline-flex items-center gap-1.5 rounded-lg bg-[var(--action-primary-bg)] px-4 py-2 text-sm font-medium text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)]"
              >
                <Check :size="16" />
                {{ requiresRealtimeUpgrade ? 'Upgrade to Pro' : isEditing ? 'Save' : 'Create' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>
