<script setup lang="ts">
import { computed } from 'vue'
import { FolderOpen, Clock, MessageSquare } from 'lucide-vue-next'
import { useProjects } from '@/composables/useProjects'
import type { ResearchSession } from '@/types/validate'

const props = defineProps<{
  sessions: ResearchSession[]
  activeSessionId: string | null
}>()

const emit = defineEmits<{
  selectSession: [sessionId: string]
}>()

const { activeProject, getProjectById } = useProjects()

// Filter sessions by active project if one is selected
const filteredSessions = computed(() => {
  if (!activeProject.value) {
    return props.sessions
  }
  return props.sessions.filter(s => s.projectId === activeProject.value?.id)
})

// Group sessions by date
const groupedSessions = computed(() => {
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime()
  const yesterday = today - 86400000
  const lastWeek = today - 7 * 86400000

  const groups: { label: string; sessions: ResearchSession[] }[] = [
    { label: 'Today', sessions: [] },
    { label: 'Yesterday', sessions: [] },
    { label: 'Previous 7 Days', sessions: [] },
    { label: 'Older', sessions: [] },
  ]

  for (const session of filteredSessions.value) {
    if (session.createdAt >= today) {
      groups[0]!.sessions.push(session)
    } else if (session.createdAt >= yesterday) {
      groups[1]!.sessions.push(session)
    } else if (session.createdAt >= lastWeek) {
      groups[2]!.sessions.push(session)
    } else {
      groups[3]!.sessions.push(session)
    }
  }

  return groups.filter(g => g.sessions.length > 0)
})

// Get the first entry's query for display
const getSessionQuery = (session: ResearchSession) => {
  // Get the oldest entry (last in array since we prepend)
  const firstEntry = session.entries[session.entries.length - 1]
  return firstEntry?.query || 'Untitled Research'
}

// Get the latest entry's state for the badge
const getSessionState = (session: ResearchSession) => {
  const latestEntry = session.entries[0]
  return latestEntry?.state || 'idle'
}

// Get entry count
const getEntryCount = (session: ResearchSession) => {
  return session.entries.length
}

const getStateBadge = (state: string) => {
  switch (state) {
    case 'results':
      return { text: 'Done', class: 'bg-mint/20 text-mint' }
    case 'scanning':
      return { text: 'Scanning', class: 'bg-blue-500/20 text-blue-400' }
    case 'planning':
      return { text: 'Planning', class: 'bg-amber-500/20 text-amber-400' }
    default:
      return { text: 'Idle', class: 'bg-slate-500/20 text-slate-400' }
  }
}
</script>

<template>
  <div class="flex-1 flex flex-col overflow-hidden">
    <!-- Header -->
    <div class="px-3 py-2">
      <h3 class="text-xs font-medium text-slate-400 uppercase tracking-wider">
        {{ activeProject ? activeProject.name : 'All Research' }}
      </h3>
    </div>

    <!-- Session List -->
    <div class="flex-1 overflow-y-auto px-1.5 pb-2">
      <div v-if="filteredSessions.length === 0" class="px-2 py-8 text-center">
        <Clock :size="24" class="mx-auto mb-2 text-slate-600" />
        <p class="text-xs text-slate-500">No research history</p>
        <p class="text-[10px] text-slate-600 mt-1">Start a new research to see it here</p>
      </div>

      <template v-else>
        <div v-for="group in groupedSessions" :key="group.label" class="mb-3">
          <p class="px-2 py-1 text-[10px] text-slate-600 uppercase tracking-wider">
            {{ group.label }}
          </p>
          <button
            v-for="session in group.sessions"
            :key="session.id"
            @click="emit('selectSession', session.id)"
            class="w-full text-left px-2 py-2 rounded-md transition-colors group"
            :class="[
              session.id === activeSessionId
                ? 'bg-white/5 text-white'
                : 'text-slate-300 hover:bg-strata-800'
            ]"
          >
            <div class="flex items-start gap-2">
              <div class="flex-1 min-w-0">
                <p class="text-sm truncate">{{ getSessionQuery(session) }}</p>
                <div class="flex items-center gap-1.5 mt-1">
                  <!-- Entry count -->
                  <span
                    v-if="getEntryCount(session) > 1"
                    class="text-[10px] text-slate-500 flex items-center gap-0.5"
                  >
                    <MessageSquare :size="9" />
                    {{ getEntryCount(session) }}
                  </span>
                  <!-- Project badge -->
                  <span
                    v-if="session.projectId && !activeProject"
                    class="text-[10px] text-slate-500 flex items-center gap-0.5"
                  >
                    <FolderOpen :size="9" />
                    {{ getProjectById(session.projectId)?.name }}
                  </span>
                  <!-- State badge -->
                  <span
                    class="px-1 py-0.5 rounded text-[9px] font-medium"
                    :class="getStateBadge(getSessionState(session)).class"
                  >
                    {{ getStateBadge(getSessionState(session)).text }}
                  </span>
                </div>
              </div>
            </div>
          </button>
        </div>
      </template>
    </div>
  </div>
</template>
