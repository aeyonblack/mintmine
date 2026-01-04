<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ChevronDown, Undo2, Redo2, Share2, X, FileText } from 'lucide-vue-next'
import type { ResearchSession } from '@/types/validate'

const props = defineProps<{
  sessions: ResearchSession[]
  activeSessionId: string
}>()

const emit = defineEmits<{
  selectSession: [sessionId: string]
  newSession: []
  export: []
  close: []
}>()

const dropdownOpen = ref(false)
const dropdownRef = ref<HTMLElement | null>(null)

const handleClickOutside = (e: MouseEvent) => {
  if (dropdownRef.value && !dropdownRef.value.contains(e.target as Node)) {
    dropdownOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})

const activeSession = computed(() =>
  props.sessions.find(s => s.id === props.activeSessionId)
)

// Get the first (oldest) entry's query for display
const getSessionQuery = (session: ResearchSession) => {
  const firstEntry = session.entries[session.entries.length - 1]
  return firstEntry?.query || 'Research Session'
}

// Get the latest entry's state
const getSessionState = (session: ResearchSession) => {
  const latestEntry = session.entries[0]
  return latestEntry?.state || 'idle'
}

const formatDate = (timestamp: number) => {
  const date = new Date(timestamp)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)

  if (diffMins < 1) return 'Just now'
  if (diffMins < 60) return `${diffMins}m ago`
  if (diffHours < 24) return `${diffHours}h ago`
  return date.toLocaleDateString()
}

const selectSession = (sessionId: string) => {
  emit('selectSession', sessionId)
  dropdownOpen.value = false
}
</script>

<template>
  <div class="h-10 lg:h-11 bg-strata-900/50 border-b border-strata-800/40 flex items-center justify-between px-2 lg:px-3 flex-shrink-0">
    <!-- Left: Title & Dropdown -->
    <div ref="dropdownRef" class="relative flex items-center gap-1.5 lg:gap-2">
      <div class="w-6 h-6 lg:w-7 lg:h-7 rounded-md lg:rounded-lg bg-mint/10 flex items-center justify-center">
        <FileText :size="12" class="text-mint" />
      </div>
      <button
        @click.stop="dropdownOpen = !dropdownOpen"
        class="flex items-center gap-1 lg:gap-1.5 px-1.5 lg:px-2 py-1 rounded-md hover:bg-strata-700/50 transition-colors group"
      >
        <span class="text-xs lg:text-sm font-medium text-white truncate max-w-[120px] lg:max-w-[200px]">
          {{ activeSession ? getSessionQuery(activeSession) : 'Research Session' }}
        </span>
        <ChevronDown
          :size="12"
          class="text-slate-400 group-hover:text-white transition-all"
          :class="dropdownOpen ? 'rotate-180' : ''"
        />
      </button>

      <!-- Dropdown Menu -->
      <Transition
        enter-active-class="transition duration-150 ease-out"
        enter-from-class="opacity-0 scale-95"
        enter-to-class="opacity-100 scale-100"
        leave-active-class="transition duration-100 ease-in"
        leave-from-class="opacity-100 scale-100"
        leave-to-class="opacity-0 scale-95"
      >
        <div
          v-if="dropdownOpen"
          class="absolute top-full left-0 mt-1 w-72 bg-strata-800 border border-strata-600 rounded-lg shadow-xl shadow-black/30 overflow-hidden z-50"
        >
          <div class="p-1.5 max-h-80 overflow-y-auto">
            <button
              v-for="session in sessions"
              :key="session.id"
              @click="selectSession(session.id)"
              class="w-full flex flex-col gap-0.5 px-3 py-2 rounded-md text-left transition-all"
              :class="[
                session.id === activeSessionId
                  ? 'bg-mint/10 text-white'
                  : 'text-slate-300 hover:bg-strata-700',
              ]"
            >
              <span class="text-sm font-medium truncate">{{ getSessionQuery(session) }}</span>
              <div class="flex items-center gap-2 text-xs text-slate-500">
                <span>{{ formatDate(session.createdAt) }}</span>
                <span
                  class="px-1.5 py-0.5 rounded text-[10px] font-medium uppercase"
                  :class="{
                    'bg-mint/20 text-mint': getSessionState(session) === 'results',
                    'bg-blue-500/20 text-blue-400': getSessionState(session) === 'scanning',
                    'bg-amber-500/20 text-amber-400': getSessionState(session) === 'planning',
                  }"
                >
                  {{ getSessionState(session) }}
                </span>
              </div>
            </button>
          </div>
        </div>
      </Transition>
    </div>

    <!-- Center: History Actions (hidden on small screens) -->
    <div class="hidden lg:flex items-center gap-0.5">
      <button
        class="p-1 rounded text-slate-600 hover:text-slate-400 transition-colors"
        title="Undo"
        disabled
      >
        <Undo2 :size="14" />
      </button>
      <button
        class="p-1 rounded text-slate-600 hover:text-slate-400 transition-colors"
        title="Redo"
        disabled
      >
        <Redo2 :size="14" />
      </button>
    </div>

    <!-- Right: Actions -->
    <div class="flex items-center gap-0.5 lg:gap-1">
      <button
        @click="emit('export')"
        class="hidden lg:flex items-center gap-1 px-2 py-1 rounded-md text-slate-400 hover:text-white hover:bg-strata-700/50 transition-colors text-xs"
      >
        <Share2 :size="12" />
        <span>Share</span>
      </button>
      <button
        @click="emit('close')"
        class="p-1 lg:p-1.5 rounded-md text-slate-500 hover:text-white hover:bg-strata-700/50 transition-colors"
        title="Close canvas"
      >
        <X :size="16" />
      </button>
    </div>
  </div>
</template>
