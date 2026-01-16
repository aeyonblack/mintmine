<script setup lang="ts">
/**
 * AudienceTab - Container for audience-related visualizations
 * Bold, minimal layout with uniform cyan/teal styling
 * Layout: Persona Distribution (full) | Experience Level (full) | Sentiment by Persona (full)
 */
import { ref, computed, onMounted } from 'vue'
import PersonaDistributionChart from '@/components/charts/PersonaDistributionChart.vue'
import ExperienceLevelChart from '@/components/charts/ExperienceLevelChart.vue'
import PersonaSentimentChart from '@/components/charts/PersonaSentimentChart.vue'
import { useCanvasFilters } from '@/stores/canvasFilters'
import {
  generatePersonaDistribution,
  generateExperienceLevels,
  generatePersonaSentiment,
  calculateAudienceTotals,
  type Persona,
  type ExperienceLevel,
  type PersonaSentiment,
} from '@/mocks/audienceMocks'
import { RotateCcw, Users } from 'lucide-vue-next'

const filterStore = useCanvasFilters()

// Chart data
const personaData = ref<Persona[]>([])
const experienceData = ref<ExperienceLevel[]>([])
const sentimentData = ref<PersonaSentiment[]>([])

// Local filter state for experience levels
const selectedExperienceLevels = ref<string[]>([])

// Totals
const totals = computed(() => calculateAudienceTotals(personaData.value))

// Initialize data
onMounted(() => {
  personaData.value = generatePersonaDistribution()
  experienceData.value = generateExperienceLevels()
  sentimentData.value = generatePersonaSentiment()
})

// Handle persona toggle
function handlePersonaToggled(personaId: string) {
  filterStore.togglePersona(personaId)
}

// Handle experience level toggle
function handleLevelToggled(levelId: string) {
  filterStore.toggleExperienceLevel(levelId)
}

// Check if audience filters are active
const hasAudienceFilters = computed(() => {
  return filterStore.personas.length > 0 || filterStore.experienceLevels.length > 0
})

// Reset audience filters
function resetAudienceFilters() {
  filterStore.personas = []
  filterStore.experienceLevels = []
}

// Filter count
const filterCount = computed(() => {
  return filterStore.personas.length + filterStore.experienceLevels.length
})
</script>

<template>
  <div class="audience-tab space-y-10">
    <!-- Section 1: Persona Distribution (full width) -->
    <section>
      <PersonaDistributionChart
        :data="personaData"
        :selected-personas="filterStore.personas"
        @persona-toggled="handlePersonaToggled"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700/50 to-transparent"></div>

    <!-- Section 2: Experience Level (full width, compact) -->
    <section>
      <ExperienceLevelChart
        :data="experienceData"
        :selected-levels="filterStore.experienceLevels"
        @level-toggled="handleLevelToggled"
      />
    </section>

    <!-- Divider -->
    <div class="h-px bg-gradient-to-r from-transparent via-strata-700/50 to-transparent"></div>

    <!-- Section 3: Sentiment by Persona (full width) -->
    <section>
      <PersonaSentimentChart
        :data="sentimentData"
        :selected-personas="filterStore.personas"
        @persona-toggled="handlePersonaToggled"
      />
    </section>

    <!-- Active filters summary -->
    <Transition
      enter-active-class="transition-all duration-300 ease-out"
      leave-active-class="transition-all duration-200 ease-in"
      enter-from-class="opacity-0 translate-y-2"
      leave-to-class="opacity-0 translate-y-2"
    >
      <div
        v-if="hasAudienceFilters"
        class="fixed bottom-6 left-1/2 -translate-x-1/2 z-50"
      >
        <div class="flex items-center gap-3 px-4 py-2.5 rounded-full bg-strata-800/95 backdrop-blur-lg border border-cyan-500/30 shadow-xl shadow-cyan-500/10">
          <Users :size="14" class="text-cyan-400" />
          <div class="text-xs text-secondary">
            <span class="text-cyan-400 font-semibold">{{ filterCount }}</span>
            {{ filterCount === 1 ? 'filter' : 'filters' }} active
          </div>
          <button
            @click="resetAudienceFilters"
            class="flex items-center gap-1.5 px-3 py-1 rounded-full bg-cyan-500/20 hover:bg-cyan-500/30 text-xs text-cyan-300 hover:text-cyan-200 transition-all"
          >
            <RotateCcw :size="12" />
            Reset
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>
