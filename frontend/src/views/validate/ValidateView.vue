<script setup lang="ts">
import { computed, ref } from 'vue'
import ResearchPlan from '@/components/validate/ResearchPlan.vue'
import ScanningState from '@/components/validate/ScanningState.vue'
import ResultsDashboard from '@/components/validate/ResultsDashboard.vue'
import ResizableSplitPane from '@/components/shared/ResizableSplitPane.vue'
import ChatPanel from '@/components/validate/ChatPanel.vue'
import CanvasHeader from '@/components/validate/CanvasHeader.vue'
import ValidateSidePanel from '@/components/validate/SidePanel/ValidateSidePanel.vue'
import { useValidation } from '@/composables/useValidation'
import { useProjects } from '@/composables/useProjects'
import type { TimePeriod, Project, ResearchEntry } from '@/types/validate'

const {
  sessions,
  activeSessionId,
  activeSession,
  activeEntry,
  canvasOpen,
  createSession,
  addEntryToSession,
  updateEntry,
  setActiveSession,
  setActiveEntry,
  closeCanvas,
  clearSession,
  executeEntryPlan,
} = useValidation()

const { activeProject, setActiveProject, clearActiveProject } = useProjects()

// Handle query submission - adds to current session or creates new one
const handleSubmit = (query: string) => {
  if (activeSession.value) {
    // Add new entry to existing session
    addEntryToSession(activeSession.value.id, query, activeProject.value?.context)
  } else {
    // Create new session with first entry
    createSession(query, activeProject.value?.id, activeProject.value?.context)
  }
}

// Start completely fresh - new session
const handleNewResearch = () => {
  clearSession()
}

const handleSelectProject = (project: Project) => {
  setActiveProject(project.id)
  clearSession()
}

const handleSelectSession = (sessionId: string) => {
  setActiveSession(sessionId)
}

// Handle clicking on an entry card in chat
const handleSelectEntry = (entryId: string) => {
  if (activeSession.value) {
    setActiveEntry(activeSession.value.id, entryId)
  }
}

const handleExport = () => {
  // TODO: Export functionality
}

const handleCloseCanvas = () => {
  closeCanvas()
}

const handleExecutePlan = async () => {
  if (activeSession.value?.id && activeEntry.value?.id) {
    await executeEntryPlan(activeSession.value.id, activeEntry.value.id)
  }
}

const handleCancelPlan = () => {
  closeCanvas()
}

const handleUpdateSources = (sources: string[]) => {
  if (activeSession.value?.id && activeEntry.value?.id) {
    updateEntry(activeSession.value.id, activeEntry.value.id, {
      selectedSources: sources,
    })
  }
}

const handleUpdateClusters = (clusters: string[]) => {
  if (activeSession.value?.id && activeEntry.value?.id) {
    updateEntry(activeSession.value.id, activeEntry.value.id, {
      selectedClusters: clusters,
    })
  }
}

const handleUpdateTimePeriod = (period: TimePeriod) => {
  if (activeSession.value?.id && activeEntry.value?.id) {
    updateEntry(activeSession.value.id, activeEntry.value.id, {
      selectedTimePeriod: period,
    })
  }
}

const handleUpdateContext = (context: string) => {
  if (activeSession.value?.id && activeEntry.value?.id && activeEntry.value.plan) {
    updateEntry(activeSession.value.id, activeEntry.value.id, {
      plan: {
        ...activeEntry.value.plan,
        context,
      },
    })
  }
}

const handleReset = () => {
  handleCloseCanvas()
}

// Show canvas when there's an active entry
const showCanvas = computed(() => canvasOpen.value && !!activeEntry.value)
</script>

<template>
  <div class="h-screen bg-strata-950 flex overflow-hidden">
    <!-- Main Content -->
    <main class="flex-1 flex overflow-hidden relative">
      <!-- Background Pattern -->
      <div class="absolute inset-0 opacity-[0.02] pointer-events-none">
        <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern
              id="validate-hexagons"
              width="56"
              height="100"
              patternUnits="userSpaceOnUse"
            >
              <path
                d="M28 66L0 50L0 16L28 0L56 16L56 50L28 66L28 100"
                fill="none"
                stroke="#A3E635"
                stroke-width="0.5"
              />
            </pattern>
          </defs>
          <rect width="100%" height="100%" fill="url(#validate-hexagons)" />
        </svg>
      </div>

      <!-- Side Panel -->
      <ValidateSidePanel
        :sessions="sessions"
        :active-session-id="activeSessionId"
        @new-research="handleNewResearch"
        @select-session="handleSelectSession"
        @select-project="handleSelectProject"
      />

      <!-- Split Pane Layout -->
      <ResizableSplitPane
        :initial-left-width="400"
        :min-left-width="320"
        :max-left-width="520"
        :show-canvas="showCanvas"
      >
        <!-- Left: Chat Panel -->
        <template #left>
          <div class="h-full flex flex-col items-center justify-center">
             <div class="w-full h-full" :class="{ 'max-w-2xl px-4 flex flex-col justify-center': !showCanvas }">
                <ChatPanel
                  :session="activeSession"
                  :active-entry-id="activeSession?.activeEntryId || null"
                  :centered="!showCanvas"
                  :active-project="activeProject"
                  @submit="handleSubmit"
                  @select-entry="handleSelectEntry"
                  @clear-project="clearActiveProject"
                />
             </div>
          </div>
        </template>

        <!-- Right: Canvas -->
        <template #right>
          <div class="h-full flex flex-col bg-strata-900 rounded-xl border border-strata-800/60 overflow-hidden shadow-xl shadow-black/40 z-10 relative">
            <!-- Canvas Header -->
            <CanvasHeader
              :sessions="sessions"
              :active-session-id="activeSessionId || ''"
              @select-session="handleSelectSession"
              @new-session="handleCloseCanvas"
              @export="handleExport"
              @close="handleCloseCanvas"
            />

            <!-- Canvas Body -->
            <div class="flex-1 overflow-hidden bg-strata-950/30">
              <!-- Planning State -->
              <ResearchPlan
                v-if="activeEntry?.state === 'planning' && activeEntry.plan"
                :plan="activeEntry.plan"
                :query="activeEntry.query"
                :selected-sources="activeEntry.selectedSources"
                :selected-clusters="activeEntry.selectedClusters"
                :selected-time-period="activeEntry.selectedTimePeriod"
                @execute="handleExecutePlan"
                @cancel="handleCancelPlan"
                @update-sources="handleUpdateSources"
                @update-clusters="handleUpdateClusters"
                @update-time-period="handleUpdateTimePeriod"
                @update-context="handleUpdateContext"
              />

              <!-- Scanning State -->
              <ScanningState
                v-else-if="activeEntry?.state === 'scanning'"
                :query="activeEntry.query"
                :progress="activeEntry.scanProgress"
                :sources="activeEntry.scanSources"
                :current-source="activeEntry.currentSource"
                :selected-sources="activeEntry.selectedSources"
              />

              <!-- Results State -->
              <ResultsDashboard
                v-else-if="activeEntry?.state === 'results' && activeEntry.result"
                :result="activeEntry.result"
                @reset="handleReset"
              />

              <!-- Empty/Loading State -->
              <div v-else class="h-full flex items-center justify-center">
                <div class="text-center text-slate-500">
                  <p class="text-sm">Loading...</p>
                </div>
              </div>
            </div>
          </div>
        </template>
      </ResizableSplitPane>
    </main>
  </div>
</template>
