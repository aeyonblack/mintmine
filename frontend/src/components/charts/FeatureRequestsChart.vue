<script setup lang="ts">
/**
 * FeatureRequestsChart - Clean list with progress bars showing feature demand
 * Visual ranking of most requested features with growth indicators
 */
import { ref, computed } from 'vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import type { FeatureRequest } from '@/mocks/keywordsMocks'
import { HelpCircle, TrendingUp, ArrowUpRight } from 'lucide-vue-next'

const props = defineProps<{
  data: FeatureRequest[]
  selectedFeatures: string[]
}>()

const emit = defineEmits<{
  (e: 'featureToggled', featureId: string): void
}>()

// Help panel state
const showHelp = ref(false)

// Accent color for Keywords tab
const accentColor = '#f59e0b'

// Check if feature is selected
function isSelected(featureId: string): boolean {
  return props.selectedFeatures.includes(featureId)
}

// Calculate max count for progress bars
const maxCount = computed(() => {
  return Math.max(...props.data.map((f) => f.count))
})

// Sort by count
const sortedFeatures = computed(() => {
  return [...props.data].sort((a, b) => b.count - a.count)
})

// Total requests
const totalRequests = computed(() => {
  return props.data.reduce((acc, f) => acc + f.count, 0)
})
</script>

<template>
  <div class="feature-requests-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-2">
        <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
          Feature Requests
        </h3>
        <button
          @click="showHelp = true"
          class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
          aria-label="Learn more"
        >
          <HelpCircle :size="14" />
        </button>
      </div>
      
      <div class="text-right">
        <div class="text-lg font-bold text-amber-400">{{ totalRequests }}</div>
        <div class="text-[10px] text-tertiary uppercase">Total Requests</div>
      </div>
    </div>
    
    <!-- Feature List -->
    <div class="space-y-3">
      <button
        v-for="(feature, index) in sortedFeatures"
        :key="feature.id"
        @click="emit('featureToggled', feature.id)"
        class="w-full text-left p-3 rounded-xl transition-all hover:bg-strata-800/50"
        :class="[
          isSelected(feature.id) 
            ? 'bg-amber-500/10 ring-1 ring-amber-500/30' 
            : 'bg-strata-800/30',
          selectedFeatures.length > 0 && !isSelected(feature.id) ? 'opacity-40' : 'opacity-100'
        ]"
      >
        <div class="flex items-start justify-between gap-3 mb-2">
          <!-- Rank & Title -->
          <div class="flex items-center gap-3">
            <span 
              class="w-6 h-6 rounded-lg flex items-center justify-center text-xs font-bold"
              :class="isSelected(feature.id) ? 'bg-amber-500 text-strata-900' : 'bg-strata-700 text-secondary'"
            >
              {{ index + 1 }}
            </span>
            <span 
              class="text-sm font-medium"
              :class="isSelected(feature.id) ? 'text-amber-400' : 'text-primary'"
            >
              {{ feature.title }}
            </span>
          </div>
          
          <!-- Growth Badge -->
          <div 
            class="flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-medium"
            :class="feature.growth > 0 ? 'bg-emerald-500/20 text-emerald-400' : 'bg-strata-700 text-tertiary'"
          >
            <ArrowUpRight v-if="feature.growth > 0" :size="10" />
            {{ feature.growth > 0 ? '+' : '' }}{{ feature.growth }}%
          </div>
        </div>
        
        <!-- Progress Bar -->
        <div class="flex items-center gap-3">
          <div class="flex-1 h-1.5 bg-strata-700 rounded-full overflow-hidden">
            <div 
              class="h-full rounded-full transition-all duration-500"
              :class="isSelected(feature.id) ? 'bg-amber-500' : 'bg-amber-500/50'"
              :style="{ width: `${(feature.count / maxCount) * 100}%` }"
            />
          </div>
          <span class="text-xs text-tertiary w-10 text-right">{{ feature.count }}</span>
        </div>
      </button>
    </div>
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Feature Requests"
      description="Top requested features extracted from user feedback. Features are clustered by semantic similarity and ranked by mention frequency."
      :how-to-use="[
        'Click any feature to filter results mentioning it',
        'Growth shows week-over-week change in mentions',
        'Bar length indicates relative demand',
      ]"
      data-source="Features are extracted using NLP clustering of product-related requests and suggestions."
      @close="showHelp = false"
    />
  </div>
</template>
