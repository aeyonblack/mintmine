<script setup lang="ts">
import { ref, computed } from 'vue'
import { RefreshCw, ArrowRight, MessageSquare, Users, Target, DollarSign, ArrowLeftRight, AlertCircle, TrendingDown, Zap, Plug, Bug, Gauge, Building, Code, ExternalLink } from 'lucide-vue-next'
import BrandIcons from './BrandIcons.vue'
import DetailPanel from './DetailPanel.vue'
import { ALL_CLUSTER_OPTIONS } from '@/composables/useValidation'
import type { ValidationResult, KanbanCard, Intensity } from '@/types/validate'

const props = defineProps<{
  result: ValidationResult
}>()

const emit = defineEmits<{
  reset: []
}>()

const selectedCard = ref<KanbanCard | null>(null)
const isPanelOpen = ref(false)

const openCard = (card: KanbanCard) => {
  selectedCard.value = card
  isPanelOpen.value = true
}

const closePanel = () => {
  isPanelOpen.value = false
  selectedCard.value = null
}

const intensityColors: Record<Intensity, string> = {
  'Critical': 'bg-red-500/20 text-red-400 border-red-500/30',
  'High': 'bg-amber-500/20 text-amber-400 border-amber-500/30',
  'Medium': 'bg-blue-500/20 text-blue-400 border-blue-500/30',
  'Low': 'bg-slate-500/20 text-slate-400 border-slate-500/30',
}

const clusterIcons: Record<string, any> = {
  user_demand: Users,
  feature_gaps: Target,
  pricing_complaints: DollarSign,
  switching_reasons: ArrowLeftRight,
  pain_points: AlertCircle,
  competitor_weaknesses: TrendingDown,
  feature_requests: Zap,
  integration_needs: Plug,
  ux_friction: Bug,
  performance_issues: Gauge,
  enterprise_blockers: Building,
  workarounds: Code,
}

const clusterColors: Record<string, { border: string; bg: string; icon: string }> = {
  mint: { border: 'border-l-mint', bg: 'bg-mint/5', icon: 'text-mint' },
  emerald: { border: 'border-l-emerald-500', bg: 'bg-emerald-500/5', icon: 'text-emerald-400' },
  red: { border: 'border-l-red-500', bg: 'bg-red-500/5', icon: 'text-red-400' },
  amber: { border: 'border-l-amber-500', bg: 'bg-amber-500/5', icon: 'text-amber-400' },
  purple: { border: 'border-l-purple-500', bg: 'bg-purple-500/5', icon: 'text-purple-400' },
  blue: { border: 'border-l-blue-500', bg: 'bg-blue-500/5', icon: 'text-blue-400' },
  pink: { border: 'border-l-pink-500', bg: 'bg-pink-500/5', icon: 'text-pink-400' },
  slate: { border: 'border-l-slate-500', bg: 'bg-slate-500/5', icon: 'text-slate-400' },
  cyan: { border: 'border-l-cyan-500', bg: 'bg-cyan-500/5', icon: 'text-cyan-400' },
  orange: { border: 'border-l-orange-500', bg: 'bg-orange-500/5', icon: 'text-orange-400' },
  indigo: { border: 'border-l-indigo-500', bg: 'bg-indigo-500/5', icon: 'text-indigo-400' },
  teal: { border: 'border-l-teal-500', bg: 'bg-teal-500/5', icon: 'text-teal-400' },
}

const columns = computed(() => {
  const selectedClusters = props.result.selectedClusters || []
  const defaultColors = { border: 'border-l-mint', bg: 'bg-mint/5', icon: 'text-mint' }

  return selectedClusters.map(clusterId => {
    const clusterOption = ALL_CLUSTER_OPTIONS.find(c => c.id === clusterId)
    const colors = clusterColors[clusterOption?.color || 'mint'] ?? defaultColors

    return {
      key: clusterId,
      title: clusterOption?.name || clusterId,
      icon: clusterIcons[clusterId] || Zap,
      borderColor: colors.border,
      headerBg: colors.bg,
      iconColor: colors.icon,
      data: props.result.kanban?.[clusterId] || [],
    }
  })
})

const totalIssues = computed(() => {
  return columns.value.reduce((sum, col) => sum + col.data.length, 0)
})
</script>

<template>
  <div class="h-full flex flex-col overflow-hidden">
    <!-- Header -->
    <div class="flex-shrink-0 px-3 lg:px-4 py-2 lg:py-3 border-b border-strata-800/30 flex items-center justify-between">
      <div class="min-w-0">
        <p class="text-[10px] lg:text-xs text-slate-500 mb-0.5">Research for</p>
        <h2 class="text-xs lg:text-sm font-medium text-white truncate">"{{ result.query }}"</h2>
      </div>
      <div class="flex items-center gap-2 flex-shrink-0">
        <span class="text-[10px] lg:text-xs text-slate-500">{{ totalIssues }} findings</span>
        <button
          @click="emit('reset')"
          class="p-1 lg:p-1.5 rounded-md hover:bg-strata-700/50 text-slate-500 hover:text-white transition-colors"
          title="New search"
        >
          <RefreshCw :size="12" />
        </button>
      </div>
    </div>

    <!-- Kanban Board -->
    <div class="flex-1 overflow-x-auto overflow-y-hidden">
      <div class="flex gap-2 lg:gap-3 p-2.5 lg:p-4 h-full min-w-max">
        <!-- Column -->
        <div
          v-for="(column, columnIndex) in columns"
          :key="column.key"
          class="w-56 lg:w-64 flex-shrink-0 flex flex-col bg-strata-900/20 rounded-md lg:rounded-lg border border-strata-800/30 overflow-hidden"
        >
          <!-- Column Header -->
          <div
            class="px-2.5 py-2 lg:p-3 border-b border-strata-800/30 border-l-2"
            :class="[column.borderColor]"
          >
            <div class="flex items-center gap-1.5 lg:gap-2">
              <component :is="column.icon" :size="12" :class="column.iconColor" />
              <h3 class="text-xs lg:text-sm font-medium text-white truncate flex-1">{{ column.title }}</h3>
              <span class="text-[10px] lg:text-xs text-slate-500 bg-strata-800/40 px-1 lg:px-1.5 py-0.5 rounded">
                {{ column.data.length }}
              </span>
            </div>
          </div>

          <!-- Cards Container -->
          <div class="flex-1 overflow-y-auto p-1.5 lg:p-2 space-y-1.5 lg:space-y-2">
            <button
              v-for="(card, cardIndex) in column.data"
              :key="card.id"
              @click="openCard(card)"
              class="w-full text-left p-2 lg:p-2.5 bg-strata-800/30 hover:bg-strata-800/50 rounded-md border border-strata-700/20 hover:border-strata-600/40 transition-colors group"
            >
              <!-- Top Row: Badge & Sources -->
              <div class="flex items-center justify-between mb-1.5">
                <span
                  class="px-1 py-0.5 text-[9px] lg:text-[10px] font-semibold rounded border"
                  :class="intensityColors[card.intensity]"
                >
                  {{ card.intensity }}
                </span>
                <div class="flex -space-x-1">
                  <div
                    v-for="source in card.sources.slice(0, 3)"
                    :key="source"
                    class="w-4 h-4 lg:w-5 lg:h-5 rounded-full bg-strata-700/50 border border-strata-600/50 flex items-center justify-center"
                  >
                    <BrandIcons :name="source as any" :size="8" />
                  </div>
                  <div
                    v-if="card.sources.length > 3"
                    class="w-4 h-4 lg:w-5 lg:h-5 rounded-full bg-strata-700/50 border border-strata-600/50 flex items-center justify-center text-[8px] text-slate-400"
                  >
                    +{{ card.sources.length - 3 }}
                  </div>
                </div>
              </div>

              <!-- Title -->
              <h4 class="text-xs lg:text-sm font-medium text-white mb-1 group-hover:text-mint transition-colors line-clamp-2">
                {{ card.title }}
              </h4>

              <!-- Summary -->
              <p class="text-[10px] lg:text-xs text-slate-500 line-clamp-2 mb-1.5">
                {{ card.summary }}
              </p>

              <!-- Footer -->
              <div class="flex items-center justify-between">
                <span class="text-[9px] lg:text-[10px] text-slate-600 flex items-center gap-1">
                  <MessageSquare :size="9" />
                  {{ card.count }}
                </span>
                <ExternalLink
                  :size="10"
                  class="text-mint/70 opacity-0 group-hover:opacity-100 transition-opacity"
                />
              </div>
            </button>

            <!-- Empty State -->
            <div
              v-if="column.data.length === 0"
              class="text-center py-4 text-slate-600 text-[10px]"
            >
              No findings
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Detail Panel -->
    <DetailPanel
      v-if="isPanelOpen && selectedCard"
      :card="selectedCard"
      @close="closePanel"
    />
  </div>
</template>
