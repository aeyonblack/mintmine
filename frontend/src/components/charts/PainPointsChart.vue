<script setup lang="ts">
/**
 * PainPointsChart - Visual list of user pain points with severity indicators
 * Shows critical issues that users are experiencing
 */
import { ref, computed } from 'vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import type { PainPoint } from '@/mocks/keywordsMocks'
import { HelpCircle, AlertTriangle, AlertCircle, Info } from 'lucide-vue-next'

const props = defineProps<{
  data: PainPoint[]
  selectedPainPoints: string[]
}>()

const emit = defineEmits<{
  (e: 'painPointToggled', painPointId: string): void
}>()

// Help panel state
const showHelp = ref(false)

// Severity config
const severityConfig = {
  high: {
    color: '#f43f5e',
    bgColor: 'bg-rose-500/20',
    textColor: 'text-rose-400',
    icon: AlertTriangle,
    label: 'Critical',
  },
  medium: {
    color: '#f59e0b',
    bgColor: 'bg-amber-500/20',
    textColor: 'text-amber-400',
    icon: AlertCircle,
    label: 'Important',
  },
  low: {
    color: '#64748b',
    bgColor: 'bg-slate-500/20',
    textColor: 'text-slate-400',
    icon: Info,
    label: 'Minor',
  },
}

// Check if pain point is selected
function isSelected(painPointId: string): boolean {
  return props.selectedPainPoints.includes(painPointId)
}

// Sort by severity then count
const sortedPainPoints = computed(() => {
  const severityOrder = { high: 0, medium: 1, low: 2 }
  return [...props.data].sort((a, b) => {
    const severityDiff = severityOrder[a.severity] - severityOrder[b.severity]
    if (severityDiff !== 0) return severityDiff
    return b.count - a.count
  })
})

// Stats
const stats = computed(() => {
  const highSeverity = props.data.filter((p) => p.severity === 'high').length
  const total = props.data.reduce((acc, p) => acc + p.count, 0)
  return { highSeverity, total }
})

// Get severity config
function getSeverity(severity: 'high' | 'medium' | 'low') {
  return severityConfig[severity]
}
</script>

<template>
  <div class="pain-points-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-2">
        <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
          Pain Points
        </h3>
        <button
          @click="showHelp = true"
          class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
          aria-label="Learn more"
        >
          <HelpCircle :size="14" />
        </button>
      </div>
      
      <div class="flex items-center gap-4">
        <div class="flex items-center gap-1.5 text-rose-400">
          <AlertTriangle :size="14" />
          <span class="text-sm font-bold">{{ stats.highSeverity }}</span>
          <span class="text-[10px] text-tertiary">critical</span>
        </div>
      </div>
    </div>
    
    <!-- Pain Points List -->
    <div class="space-y-2">
      <button
        v-for="painPoint in sortedPainPoints"
        :key="painPoint.id"
        @click="emit('painPointToggled', painPoint.id)"
        class="w-full text-left p-3 rounded-xl transition-all hover:bg-strata-800/50 flex items-center gap-3"
        :class="[
          isSelected(painPoint.id) 
            ? 'ring-1 ring-rose-500/30 bg-rose-500/5' 
            : 'bg-strata-800/30',
          selectedPainPoints.length > 0 && !isSelected(painPoint.id) ? 'opacity-40' : 'opacity-100'
        ]"
      >
        <!-- Severity Icon -->
        <div 
          class="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0"
          :class="getSeverity(painPoint.severity).bgColor"
        >
          <component 
            :is="getSeverity(painPoint.severity).icon" 
            :size="16" 
            :class="getSeverity(painPoint.severity).textColor"
          />
        </div>
        
        <!-- Content -->
        <div class="flex-1 min-w-0">
          <div class="flex items-center justify-between gap-2">
            <span 
              class="text-sm font-medium truncate"
              :class="isSelected(painPoint.id) ? 'text-rose-400' : 'text-primary'"
            >
              {{ painPoint.theme }}
            </span>
            <span 
              class="text-xs px-2 py-0.5 rounded-full flex-shrink-0"
              :class="[getSeverity(painPoint.severity).bgColor, getSeverity(painPoint.severity).textColor]"
            >
              {{ getSeverity(painPoint.severity).label }}
            </span>
          </div>
          
          <!-- Sentiment Bar -->
          <div class="flex items-center gap-2 mt-1.5">
            <div class="flex-1 h-1 bg-strata-700 rounded-full overflow-hidden">
              <div 
                class="h-full rounded-full bg-gradient-to-r from-rose-500 to-rose-400"
                :style="{ width: `${Math.abs(painPoint.sentiment)}%` }"
              />
            </div>
            <span class="text-[10px] text-tertiary w-16 text-right">
              {{ painPoint.count }} mentions
            </span>
          </div>
        </div>
      </button>
    </div>
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Pain Points"
      description="User frustrations and complaints extracted from feedback. Pain points are categorized by severity based on frequency and sentiment intensity."
      :how-to-use="[
        'Critical (red) = frequent and highly negative',
        'Important (amber) = moderate frequency or sentiment',
        'Minor (gray) = less frequent mentions',
        'Click any pain point to filter related results'
      ]"
      data-source="Pain points are identified using sentiment analysis and complaint pattern detection."
      @close="showHelp = false"
    />
  </div>
</template>
