<script setup lang="ts">
import { ref, computed } from 'vue'
import { Plus, History, FolderOpen, SidebarClose, SidebarOpen } from 'lucide-vue-next'
import { RouterLink } from 'vue-router'
import LogoSvg from '@/assets/logo_mintmine.svg'
import SidePanelHistory from './SidePanelHistory.vue'
import SidePanelProjects from './SidePanelProjects.vue'
import { useProjects } from '@/composables/useProjects'
import type { SidePanelView, ResearchSession, Project } from '@/types/validate'

const props = defineProps<{
  sessions: ResearchSession[]
  activeSessionId: string | null
}>()

const emit = defineEmits<{
  newResearch: []
  selectSession: [sessionId: string]
  selectProject: [project: Project]
}>()

const { activeProject } = useProjects()

const isExpanded = ref(true)
const activeView = ref<SidePanelView>('history')

const panelWidth = computed(() => isExpanded.value ? 260 : 56)

const navItems: { id: SidePanelView | 'new'; icon: any; label: string }[] = [
  { id: 'new', icon: Plus, label: 'New Research' },
  { id: 'history', icon: History, label: 'History' },
  { id: 'projects', icon: FolderOpen, label: 'Projects' },
]

const handleNavClick = (id: SidePanelView | 'new') => {
  if (id === 'new') {
    emit('newResearch')
  } else {
    activeView.value = id
    if (!isExpanded.value) {
      isExpanded.value = true
    }
  }
}

const handleSelectSession = (sessionId: string) => {
  emit('selectSession', sessionId)
}

const handleSelectProject = (project: Project) => {
  emit('selectProject', project)
}
</script>

<template>
  <div
    class="h-full flex flex-col bg-strata-950 border-r border-strata-800/30 transition-all duration-300 ease-out flex-shrink-0"
    :style="{ width: `${panelWidth}px` }"
  >
    <!-- Header with Logo -->
    <div class="flex items-center h-16 px-4 border-b border-strata-800/30">
      <RouterLink
        to="/"
        class="flex items-center gap-3 group flex-1 min-w-0"
      >
        <img
          :src="LogoSvg"
          alt="MintMine"
          class="h-7 w-7 flex-shrink-0 group-hover:scale-110 transition-transform"
        />
        <span
          v-if="isExpanded"
          class="font-bold text-lg text-white group-hover:text-mint transition-colors truncate tracking-tight"
        >
          MintMine
        </span>
      </RouterLink>

      <!-- Collapse Toggle -->
      <button
        @click="isExpanded = !isExpanded"
        :title="isExpanded ? 'Collapse sidebar' : 'Expand sidebar'"
        class="w-8 h-8 flex items-center justify-center rounded-lg text-slate-500 hover:text-white hover:bg-strata-800 transition-all"
      >
        <component :is="isExpanded ? SidebarClose : SidebarOpen" :size="18" />
      </button>
    </div>

    <!-- Navigation -->
    <div class="flex flex-col pt-3 gap-0.5 px-2">
      <button
        v-for="item in navItems"
        :key="item.id"
        @click="handleNavClick(item.id)"
        :title="!isExpanded ? item.label : undefined"
        class="flex items-center gap-2.5 px-3 py-2.5 rounded-lg transition-colors group relative"
        :class="[
          item.id !== 'new' && activeView === item.id
            ? 'bg-white/5 text-white'
            : item.id === 'new'
              ? 'text-white hover:bg-white/5'
              : 'text-slate-500 hover:bg-strata-800/80 hover:text-white'
        ]"
      >
        <component :is="item.icon" :size="18" class="flex-shrink-0" />
        <span
          v-if="isExpanded"
          class="text-sm font-medium truncate"
        >
          {{ item.label }}
        </span>

        <!-- Tooltip when collapsed -->
        <span
          v-if="!isExpanded"
          class="absolute left-full ml-2 px-2 py-1 bg-strata-800 text-white text-xs rounded opacity-0 group-hover:opacity-100 pointer-events-none whitespace-nowrap z-50 shadow-lg border border-strata-700/50"
        >
          {{ item.label }}
        </span>
      </button>
    </div>

    <!-- Active Project Indicator -->
    <div
      v-if="activeProject && isExpanded"
      class="mx-2 mt-3 px-2.5 py-2 bg-strata-800/50 border border-strata-700/30 rounded-lg"
    >
      <div class="flex items-center gap-1.5">
        <FolderOpen :size="12" class="text-slate-400 flex-shrink-0" />
        <span class="text-xs text-slate-300 truncate">{{ activeProject.name }}</span>
      </div>
    </div>

    <!-- Divider -->
    <div class="mx-2 my-2 border-t border-strata-800/30" />

    <!-- Content Area -->
    <div v-if="isExpanded" class="flex-1 overflow-hidden flex flex-col">
      <SidePanelHistory
        v-if="activeView === 'history'"
        :sessions="sessions"
        :active-session-id="activeSessionId"
        @select-session="handleSelectSession"
      />
      <SidePanelProjects
        v-else-if="activeView === 'projects'"
        @select-project="handleSelectProject"
      />
    </div>

    <!-- Footer -->
    <div v-if="isExpanded" class="p-3 border-t border-strata-800/30">
      <p class="text-[10px] text-slate-600 text-center">
        AI-powered idea validation
      </p>
    </div>
  </div>
</template>
