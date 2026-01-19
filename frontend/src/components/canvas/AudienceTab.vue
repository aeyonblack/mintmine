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
import CanvasFilterPill from '@/components/canvas/CanvasFilterPill.vue'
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
import { Users } from 'lucide-vue-next'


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
    <CanvasFilterPill
      :filter-count="filterCount"
      color-theme="cyan"
      @reset="resetAudienceFilters"
    />
  </div>
</template>
