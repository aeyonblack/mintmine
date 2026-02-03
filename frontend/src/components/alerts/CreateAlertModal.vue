<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { X, Check, ChevronLeft, ChevronRight, ChevronDown, Clock } from 'lucide-vue-next'
import type { SearchMode } from '@/types/search'
import type { Alert } from '@/types/alert'
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'
import WhatsAppIcon from '@/assets/whatsapp-icon-logo-svgrepo-com.svg'
import TelegramIcon from '@/assets/telegram-svgrepo-com.svg'

const props = defineProps<{
  open: boolean
  mode: SearchMode
  query: string
  keywords: string[]
  sources: string[]
  alert?: Alert // When provided, modal operates in edit mode
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'create', alert: any): void
  (e: 'update', alertId: string, payload: any): void
}>()

const isEditing = computed(() => !!props.alert)

// 3-step flow
const currentStep = ref(1)
const totalSteps = 3

// Alert state
const alertName = ref('')
const queryValue = ref('') // Editable in edit mode; read-only in create mode
const selectedSources = ref<string[]>([])
const frequency = ref<'daily' | 'weekly'>('weekly')
const weekDay = ref<'monday' | 'tuesday' | 'wednesday' | 'thursday' | 'friday'>('monday')
const dailyTime = ref('09:00')
const emailEnabled = ref(true)
const telegramEnabled = ref(false)
const whatsappEnabled = ref(false)

// Filters (Step 1)
const subreddits = ref<string[]>([])
const subredditInput = ref('')
const minEngagement = ref<number | null>(null)

// Dropdown states
const dayDropdownOpen = ref(false)
const timeDropdownOpen = ref(false)
const dayButtonRef = ref<HTMLElement | null>(null)
const timeButtonRef = ref<HTMLElement | null>(null)
const dayPopupPos = ref({ top: 0, left: 0 })
const timePopupPos = ref({ top: 0, left: 0 })

// Sources
const availableSources = [
  { id: 'reddit', name: 'Reddit', icon: RedditIcon, iconType: 'image' as const },
  { id: 'hackernews', name: 'Hacker News', icon: 'hn', iconType: 'svg' as const },
  { id: 'producthunt', name: 'Product Hunt', icon: ProductHuntIcon, iconType: 'image' as const },
]

// Channels
const availableChannels = [
  { id: 'email', name: 'Email', icon: 'email', enabled: emailEnabled, isPro: false },
  { id: 'telegram', name: 'Telegram', icon: TelegramIcon, enabled: telegramEnabled, isPro: false },
  { id: 'whatsapp', name: 'WhatsApp', icon: WhatsAppIcon, enabled: whatsappEnabled, isPro: false },
]

// Days (Monday - Friday only)
const weekDays = [
  { value: 'monday', label: 'Monday' },
  { value: 'tuesday', label: 'Tuesday' },
  { value: 'wednesday', label: 'Wednesday' },
  { value: 'thursday', label: 'Thursday' },
  { value: 'friday', label: 'Friday' },
]

// Times (5 good times)
const timeOptions = ['09:00', '13:00', '17:00', '21:00']

// Watch for modal open
watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      currentStep.value = 1
      dayDropdownOpen.value = false
      timeDropdownOpen.value = false

      if (props.alert) {
        // Edit mode — pre-fill from existing alert
        alertName.value = props.alert.name
        queryValue.value = props.alert.query
        selectedSources.value = [...props.alert.sources]
        frequency.value = props.alert.frequency as 'daily' | 'weekly'
        emailEnabled.value = props.alert.email_enabled
        telegramEnabled.value = props.alert.telegram_enabled
        whatsappEnabled.value = props.alert.whatsapp_enabled
        subreddits.value = props.alert.filters?.subreddits
          ? [...props.alert.filters.subreddits]
          : []
        minEngagement.value = props.alert.filters?.min_engagement ?? null
      } else {
        // Create mode — initialise from search context
        alertName.value = props.query || ''
        queryValue.value = props.query || ''
        selectedSources.value = props.sources ? [...props.sources] : []
        frequency.value = 'weekly'
        weekDay.value = 'monday'
        dailyTime.value = '09:00'
        emailEnabled.value = true
        telegramEnabled.value = false
        whatsappEnabled.value = false
        subreddits.value = []
        minEngagement.value = null
      }
      subredditInput.value = ''
    }
  },
)

// Step validation
const canProceed = computed(() => {
  if (currentStep.value === 1)
    return alertName.value.trim() !== '' && selectedSources.value.length > 0
  if (currentStep.value === 2)
    return emailEnabled.value || telegramEnabled.value || whatsappEnabled.value
  return true
})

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
  timeDropdownOpen.value = false
}

const selectDay = (day: string) => {
  weekDay.value = day as any
  dayDropdownOpen.value = false
}

// Time dropdown
const toggleTimeDropdown = () => {
  if (!timeButtonRef.value) return
  if (!timeDropdownOpen.value) {
    const rect = timeButtonRef.value.getBoundingClientRect()
    timePopupPos.value = {
      top: rect.bottom + 8,
      left: rect.left,
    }
  }
  timeDropdownOpen.value = !timeDropdownOpen.value
  dayDropdownOpen.value = false
}

const selectTime = (time: string) => {
  dailyTime.value = time
  timeDropdownOpen.value = false
}

// Click outside handler
const handleClickOutside = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (!target.closest('.dropdown-day') && !target.closest('.dropdown-time')) {
    dayDropdownOpen.value = false
    timeDropdownOpen.value = false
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
  if (channelId === 'telegram') telegramEnabled.value = !telegramEnabled.value
  if (channelId === 'whatsapp') whatsappEnabled.value = !whatsappEnabled.value
}

// Subreddit tag management
function addSubreddit() {
  const value = subredditInput.value.trim().replace(/^r\//, '')
  if (value && !subreddits.value.includes(value)) {
    subreddits.value.push(value)
  }
  subredditInput.value = ''
}

function removeSubreddit(index: number) {
  subreddits.value.splice(index, 1)
}

function handleSubredditKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter') {
    e.preventDefault()
    addSubreddit()
  } else if (e.key === 'Backspace' && !subredditInput.value && subreddits.value.length > 0) {
    subreddits.value.pop()
  }
}

function submitAlert() {
  const filters: Record<string, any> = {}
  if (subreddits.value.length > 0) filters.subreddits = subreddits.value
  if (minEngagement.value != null && minEngagement.value > 0) filters.min_engagement = minEngagement.value

  if (isEditing.value) {
    emit('update', props.alert!.id, {
      name: alertName.value,
      query: queryValue.value,
      sources: selectedSources.value,
      frequency: frequency.value,
      filters,
      email_enabled: emailEnabled.value,
      telegram_enabled: telegramEnabled.value,
      whatsapp_enabled: whatsappEnabled.value,
    })
  } else {
    emit('create', {
      name: alertName.value || props.query || 'My Alert',
      query: queryValue.value || props.query || alertName.value,
      sources: selectedSources.value,
      mode: props.mode,
      frequency: frequency.value,
      filters,
      email_enabled: emailEnabled.value,
      telegram_enabled: telegramEnabled.value,
      whatsapp_enabled: whatsappEnabled.value,
      timezone: Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC',
    })
  }
  emit('close')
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
          class="bg-strata-900 rounded-2xl shadow-2xl border border-strata-700 w-full max-w-xl flex flex-col"
          @click.stop
        >
          <!-- Header -->
          <div class="px-6 pt-6 pb-4 border-b border-strata-800">
            <div class="flex items-center justify-between mb-6">
              <h2 class="text-lg font-semibold text-primary">{{ isEditing ? 'Edit Alert' : 'Create Alert' }}</h2>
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
                  >Subreddits <span class="text-tertiary normal-case font-normal">(optional)</span></label
                >
                <div class="min-h-[44px] px-3 py-2 bg-strata-800 border border-strata-700 rounded-lg flex flex-wrap gap-2 items-center">
                  <span
                    v-for="(sub, idx) in subreddits"
                    :key="idx"
                    class="inline-flex items-center gap-1 px-2 py-0.5 bg-strata-850 border border-strata-700 text-tertiary text-xs font-medium rounded-md"
                  >
                    r/{{ sub }}
                    <button
                      type="button"
                      @click="removeSubreddit(idx)"
                      class="text-tertiary hover:text-primary transition-colors"
                    >
                      <X :size="10" />
                    </button>
                  </span>
                  <input
                    v-model="subredditInput"
                    type="text"
                    placeholder="e.g. startups"
                    class="flex-1 min-w-[80px] bg-transparent border-none outline-none text-sm text-primary placeholder-tertiary"
                    @keydown="handleSubredditKeydown"
                    @blur="addSubreddit"
                  />
                </div>
                <p class="text-xs text-tertiary mt-1">Press Enter to add • leave empty to search all</p>
              </div>

              <!-- Min engagement filter -->
              <div>
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Min engagement <span class="text-tertiary normal-case font-normal">(optional)</span></label
                >
                <input
                  v-model.number="minEngagement"
                  type="number"
                  min="1"
                  placeholder="e.g. 5"
                  class="w-full px-3 py-2.5 bg-strata-800 border border-strata-700 rounded-lg text-sm text-primary placeholder-tertiary focus:outline-none focus:border-blue-500 transition-colors"
                />
                <p class="text-xs text-tertiary mt-1">Only include results with at least this many upvotes</p>
              </div>
            </div>

            <!-- Step 2: Delivery -->
            <div v-if="currentStep === 2" class="space-y-5">
              <div>
                <label class="block text-xs font-medium uppercase tracking-wide mb-2"
                  >Channels</label
                >
                <div class="space-y-1.5">
                  <button
                    v-for="channel in availableChannels"
                    :key="channel.id"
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
                </div>
              </div>

              <!-- Weekly: Day Selection -->
              <div v-if="frequency === 'weekly'">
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

              <!-- Daily: Time Selection -->
              <div v-if="frequency === 'daily'">
                <label class="block text-xs font-medium uppercase tracking-wide mb-2">Time</label>
                <div class="relative dropdown-time">
                  <button
                    ref="timeButtonRef"
                    @click.stop="toggleTimeDropdown"
                    class="w-full flex items-center gap-3 px-3 py-2.5 bg-strata-800 border border-strata-700 rounded-lg hover:border-strata-600 transition-colors text-left"
                  >
                    <Clock :size="16" class="text-tertiary flex-shrink-0" />
                    <span class="flex-1 text-sm font-medium text-primary">{{ dailyTime }}</span>
                    <ChevronDown :size="14" class="text-tertiary flex-shrink-0" />
                  </button>

                  <!-- Time Dropdown -->
                  <Teleport to="body">
                    <div
                      v-if="timeDropdownOpen"
                      class="dropdown-time fixed w-56 bg-elevated border border-strata-700 rounded-2xl shadow-2xl overflow-hidden z-[110]"
                      :style="{ top: `${timePopupPos.top}px`, left: `${timePopupPos.left}px` }"
                    >
                      <div class="p-2">
                        <button
                          v-for="time in timeOptions"
                          :key="time"
                          @click.stop="selectTime(time)"
                          class="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary text-secondary"
                        >
                          <Clock :size="16" class="shrink-0 text-tertiary" />
                          <span class="text-sm flex-1 font-medium">{{ time }}</span>
                          <Check
                            v-if="dailyTime === time"
                            :size="16"
                            class="text-blue-500 flex-shrink-0"
                          />
                        </button>
                      </div>
                    </div>
                  </Teleport>
                </div>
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
