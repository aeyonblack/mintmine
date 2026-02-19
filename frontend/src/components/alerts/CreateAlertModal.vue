<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { X, Check, ChevronLeft, ChevronRight, ChevronDown, Clock, Hash } from 'lucide-vue-next'
import type { SearchMode } from '@/types/search'
import type { Alert } from '@/types/alert'
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'
import WhatsAppIcon from '@/assets/whatsapp-icon-logo-svgrepo-com.svg'
import TelegramIcon from '@/assets/telegram-svgrepo-com.svg'
import SlackIcon from '@/assets/slack-icon-svgrepo-com.svg'
import DiscordIcon from '@/assets/discord-svgrepo-com.svg'
import { getChannelStatus } from '@/services/notifications'
import { supabase } from '@/services/supabase'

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
  (e: 'create', alert: any): void
  (e: 'update', alertId: string, payload: any): void
}>()

const userTimeZone = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'

const isEditing = computed(() => !!props.alert)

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
const realtimeInterval = ref<15 | 30 | 45 | 60>(15)
const emailEnabled = ref(true)
const telegramEnabled = ref(false)
const whatsappEnabled = ref(false)
const slackEnabled = ref(false)
const discordEnabled = ref(false)
const telegramConnected = ref(false)
const whatsappConnected = ref(false)
const slackConnected = ref(false)
const discordConnected = ref(false)
const telegramConnectUrl = ref<string | null>(null)
const whatsappConnectUrl = ref<string | null>(null)
const slackConnectUrl = ref<string | null>(null)
const discordConnectUrl = ref<string | null>(null)
const channelStatusLoading = ref(false)

const slackConnectFallback = import.meta.env.VITE_SLACK_CONNECT_URL || '/api/slack/connect'
const discordConnectFallback = import.meta.env.VITE_DISCORD_CONNECT_URL || '/#integrations'

// Filters (Step 1)
const subreddits = ref<string[]>([])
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

// Channels
const availableChannels = computed(() => [
  { id: 'email', name: 'Email', icon: 'email', enabled: emailEnabled, connected: true },
  {
    id: 'telegram',
    name: 'Telegram',
    icon: TelegramIcon,
    enabled: telegramEnabled,
    connected: telegramConnected.value,
    connectUrl: telegramConnectUrl.value,
  },
  {
    id: 'slack',
    name: 'Slack',
    icon: SlackIcon,
    enabled: slackEnabled,
    connected: slackConnected.value,
    connectUrl: slackConnectUrl.value,
  },
  {
    id: 'discord',
    name: 'Discord',
    icon: DiscordIcon,
    enabled: discordEnabled,
    connected: discordConnected.value,
    connectUrl: discordConnectUrl.value,
  },
  {
    id: 'whatsapp',
    name: 'WhatsApp',
    icon: WhatsAppIcon,
    enabled: whatsappEnabled,
    connected: whatsappConnected.value,
    connectUrl: whatsappConnectUrl.value,
  },
])

// Days (Monday - Friday only)
const weekDays = [
  { value: 'monday', label: 'Monday' },
  { value: 'tuesday', label: 'Tuesday' },
  { value: 'wednesday', label: 'Wednesday' },
  { value: 'thursday', label: 'Thursday' },
  { value: 'friday', label: 'Friday' },
]

const realtimeIntervals = [
  { value: 15, label: 'Every 15 min' },
  { value: 30, label: 'Every 30 min' },
  { value: 45, label: 'Every 45 min' },
  { value: 60, label: 'Every hour' },
]

// Subreddit dropdown helpers (scale to large lists)
const MAX_VISIBLE_DEFAULT = 80
const MAX_VISIBLE_SEARCH = 200

const allSubredditOptions = computed(() => {
  const options = props.subredditOptions ?? []
  if (options.length > 0) return options
  return subreddits.value
})
const normalizedSubredditSearch = computed(() => subredditSearch.value.trim().toLowerCase())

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
  if (subreddits.value.length === 0) return 'All Subreddits'
  if (subreddits.value.length === 1) return `r/${subreddits.value[0]}`
  return `${subreddits.value.length} Subreddits`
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
        frequency.value = props.alert.frequency as 'daily' | 'weekly'
        emailEnabled.value = props.alert.email_enabled
        telegramEnabled.value = props.alert.telegram_enabled
        whatsappEnabled.value = props.alert.whatsapp_enabled
        slackEnabled.value = props.alert.slack_enabled ?? false
        discordEnabled.value = props.alert.discord_enabled ?? false
        dailyTime.value = props.alert.schedule_time || '09:00'
        weeklyTime.value = props.alert.schedule_time || '09:00'
        if (props.alert.schedule_day) {
          weekDay.value = props.alert.schedule_day as any
        }
        realtimeInterval.value = (props.alert.schedule_interval_minutes as any) || 15
        subreddits.value = props.alert.filters?.subreddits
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
        telegramEnabled.value = false
        whatsappEnabled.value = false
        slackEnabled.value = false
        discordEnabled.value = false
        subreddits.value = props.subreddits ? [...props.subreddits] : []
        minEngagement.value = 1
        realtimeInterval.value = 15
      }

      loadChannelStatus()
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
  if (currentStep.value === 2)
    return (
      emailEnabled.value ||
      telegramEnabled.value ||
      whatsappEnabled.value ||
      slackEnabled.value ||
      discordEnabled.value
    )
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
    subreddits.value = []
    return
  }
  const index = subreddits.value.indexOf(subreddit)
  if (index > -1) {
    subreddits.value.splice(index, 1)
  } else {
    subreddits.value.push(subreddit)
  }
}

const isSubredditSelected = (subreddit: string) => {
  if (subreddit === '') return subreddits.value.length === 0
  return subreddits.value.includes(subreddit)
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

const selectDay = (day: string) => {
  weekDay.value = day as any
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

function toggleChannel(channelId: string) {
  if (channelId === 'email') emailEnabled.value = !emailEnabled.value
  if (channelId === 'telegram' && telegramConnected.value)
    telegramEnabled.value = !telegramEnabled.value
  if (channelId === 'whatsapp' && whatsappConnected.value)
    whatsappEnabled.value = !whatsappEnabled.value
  if (channelId === 'slack' && slackConnected.value) slackEnabled.value = !slackEnabled.value
  if (channelId === 'discord' && discordConnected.value)
    discordEnabled.value = !discordEnabled.value
}

function submitAlert() {
  const filters: Record<string, any> = {}
  if (subreddits.value.length > 0) filters.subreddits = subreddits.value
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
      email_enabled: emailEnabled.value,
      telegram_enabled: telegramEnabled.value,
      whatsapp_enabled: whatsappEnabled.value,
      slack_enabled: slackEnabled.value,
      discord_enabled: discordEnabled.value,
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
      email_enabled: emailEnabled.value,
      telegram_enabled: telegramEnabled.value,
      whatsapp_enabled: whatsappEnabled.value,
      slack_enabled: slackEnabled.value,
      discord_enabled: discordEnabled.value,
      timezone: userTimeZone,
    })
  }
  emit('close')
}

const selectedDayLabel = computed(
  () => weekDays.find((d) => d.value === weekDay.value)?.label || 'Monday',
)

async function loadChannelStatus() {
  channelStatusLoading.value = true
  try {
    const status = await getChannelStatus()
    telegramConnected.value = status.telegram?.connected ?? false
    whatsappConnected.value = status.whatsapp?.connected ?? false
    telegramConnectUrl.value = status.telegram?.connect_url ?? null
    whatsappConnectUrl.value = status.whatsapp?.connect_url ?? null
    slackConnected.value = status.slack?.connected ?? false
    discordConnected.value = status.discord?.connected ?? false
    slackConnectUrl.value = status.slack?.connect_url ?? slackConnectFallback
    discordConnectUrl.value = status.discord?.connect_url ?? discordConnectFallback

    if (!telegramConnected.value) {
      telegramEnabled.value = false
    }
    if (!whatsappConnected.value) {
      whatsappEnabled.value = false
    }
    if (!slackConnected.value) {
      slackEnabled.value = false
    }
    if (!discordConnected.value) {
      discordEnabled.value = false
    }
  } catch {
    telegramConnected.value = false
    whatsappConnected.value = false
    slackConnected.value = false
    discordConnected.value = false
    telegramConnectUrl.value = null
    whatsappConnectUrl.value = null
    slackConnectUrl.value = slackConnectFallback
    discordConnectUrl.value = discordConnectFallback
    telegramEnabled.value = false
    whatsappEnabled.value = false
    slackEnabled.value = false
    discordEnabled.value = false
  } finally {
    channelStatusLoading.value = false
  }
}

function _shouldAttachAccessToken(url: string) {
  return /\/api\/(slack|discord)\/connect/.test(url)
}

function _appendAccessToken(url: string, accessToken: string) {
  const parsed = new URL(url, window.location.origin)
  parsed.searchParams.set('access_token', accessToken)
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return parsed.toString()
  }
  return `${parsed.pathname}${parsed.search}${parsed.hash}`
}

async function openConnectLink(url: string) {
  let targetUrl = url
  if (_shouldAttachAccessToken(url)) {
    const { data } = await supabase.auth.getSession()
    const accessToken = data.session?.access_token
    if (accessToken) {
      targetUrl = _appendAccessToken(url, accessToken)
    }
  }

  window.open(targetUrl, '_blank', 'noopener')
}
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
          class="bg-strata-900 rounded-2xl shadow-2xl border border-strata-700 w-full max-w-xl flex flex-col"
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
                      ? 'bg-blue-500 w-8'
                      : i < currentStep
                        ? 'bg-blue-500'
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
                  class="w-full px-3 py-2.5 bg-strata-800 border border-strata-700 rounded-lg text-sm text-primary placeholder-tertiary focus:outline-none focus:border-blue-500 transition-colors"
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
                  class="w-full px-3 py-2.5 bg-strata-800 border border-strata-700 rounded-lg text-sm text-primary placeholder-tertiary focus:outline-none focus:border-blue-500 transition-colors resize-none"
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
                        class="w-5 h-5 rounded-md bg-blue-500 flex items-center justify-center"
                      >
                        <Check :size="14" class="text-white" />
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
                        />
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
              <div>
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Channels</label
                >
                <div class="space-y-1.5">
                  <template v-for="channel in availableChannels" :key="channel.id">
                    <button
                      v-if="channel.id === 'email' || channel.connected"
                      @click="toggleChannel(channel.id)"
                      class="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-strata-800 transition-colors group"
                    >
                      <div class="w-5 h-5 flex-shrink-0 flex items-center justify-center">
                        <svg
                          v-if="channel.icon === 'email'"
                          viewBox="0 0 24 24"
                          class="w-5 h-5 text-secondary"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                        >
                          <rect x="2" y="4" width="20" height="16" rx="2" />
                          <path d="m2 7 10 6 10-6" />
                        </svg>
                        <img
                          v-else
                          :src="channel.icon"
                          :alt="channel.name"
                          class="w-5 h-5 object-contain"
                        />
                      </div>
                      <span
                        class="flex-1 text-sm font-medium text-secondary group-hover:text-primary text-left"
                        >{{ channel.name }}</span
                      >
                      <div class="w-5 h-5 flex-shrink-0 flex items-center justify-center">
                        <div
                          v-if="channel.enabled.value"
                          class="w-5 h-5 rounded-md bg-blue-500 flex items-center justify-center"
                        >
                          <Check :size="14" class="text-white" />
                        </div>
                        <div v-else class="w-5 h-5 rounded-md border-2 border-strata-600" />
                      </div>
                    </button>

                    <div
                      v-else
                      class="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg bg-strata-850/60 border border-strata-800"
                    >
                      <div class="w-5 h-5 flex-shrink-0 flex items-center justify-center">
                        <img
                          :src="channel.icon"
                          :alt="channel.name"
                          class="w-5 h-5 object-contain"
                        />
                      </div>
                      <span class="flex-1 text-sm font-medium text-secondary text-left">
                        {{ channel.name }}
                        <span class="text-tertiary font-normal">· Not connected</span>
                      </span>
                      <button
                        v-if="channel.connectUrl"
                        type="button"
                        @click="openConnectLink(channel.connectUrl)"
                        class="px-3 py-1.5 rounded-lg border border-strata-700 bg-strata-900 text-xs font-semibold text-primary hover:bg-strata-800 transition-colors"
                      >
                        Connect
                      </button>
                      <button
                        v-else
                        disabled
                        class="px-3 py-1.5 rounded-lg border border-strata-800 bg-strata-900 text-xs font-semibold text-tertiary cursor-not-allowed"
                      >
                        {{ channelStatusLoading ? 'Checking…' : 'Connect' }}
                      </button>
                    </div>
                  </template>
                </div>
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
                    @click="frequency = 'weekly'"
                    class="flex-1 px-3 py-2.5 rounded-lg border text-sm font-medium transition-all"
                    :class="
                      frequency === 'weekly'
                        ? 'border-blue-500 bg-blue-500/5 text-blue-400'
                        : 'border-strata-700 bg-strata-800 hover:border-strata-600'
                    "
                  >
                    Weekly
                  </button>
                  <button
                    @click="frequency = 'daily'"
                    class="flex-1 px-3 py-2.5 rounded-lg border text-sm font-medium transition-all"
                    :class="
                      frequency === 'daily'
                        ? 'border-blue-500 bg-blue-500/5 text-blue-400'
                        : 'border-strata-700 bg-strata-800 hover:border-strata-600'
                    "
                  >
                    Daily
                  </button>
                  <button
                    @click="frequency = 'realtime'"
                    class="flex-1 px-3 py-2.5 rounded-lg border text-sm font-medium transition-all"
                    :class="
                      frequency === 'realtime'
                        ? 'border-blue-500 bg-blue-500/5 text-blue-400'
                        : 'border-strata-700 bg-strata-800 hover:border-strata-600'
                    "
                  >
                    Real-time
                  </button>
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
                              class="text-blue-500 flex-shrink-0"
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
                    class="px-3 py-2.5 rounded-lg border text-sm font-medium transition-all text-left"
                    :class="
                      realtimeInterval === interval.value
                        ? 'border-blue-500 bg-blue-500/5 text-blue-400'
                        : 'border-strata-700 bg-strata-800 hover:border-strata-600'
                    "
                  >
                    {{ interval.label }}
                  </button>
                </div>
                <p class="text-xs text-tertiary mt-1">
                  Checks every {{ realtimeInterval }} minutes until stopped.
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
                class="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-500 hover:bg-blue-600 disabled:bg-strata-700 disabled:cursor-not-allowed text-white rounded-lg text-sm font-medium transition-colors"
              >
                Continue
                <ChevronRight :size="16" />
              </button>

              <button
                v-else
                @click="submitAlert"
                class="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-lg text-sm font-medium transition-colors"
              >
                <Check :size="16" />
                {{ isEditing ? 'Save' : 'Create' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>
