<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { Play, X, Check, Settings2, Calendar } from 'lucide-vue-next'
import BrandIcons from './BrandIcons.vue'
import { ALL_DATA_SOURCES, ALL_CLUSTER_OPTIONS } from '@/composables/useValidation'
import type { ResearchPlan, TimePeriod } from '@/types/validate'

const props = defineProps<{
  plan: ResearchPlan
  query: string
  selectedSources: string[]
  selectedClusters: string[]
  selectedTimePeriod?: TimePeriod
}>()

const emit = defineEmits<{
  execute: []
  cancel: []
  updateSources: [sources: string[]]
  updateClusters: [clusters: string[]]
  updateTimePeriod: [period: TimePeriod]
  updateContext: [context: string]
}>()

const localSources = ref<string[]>([...props.selectedSources])
const localClusters = ref<string[]>([...props.selectedClusters])
const localTimePeriod = ref<TimePeriod>(props.selectedTimePeriod || 'last_year')
const localContext = ref(props.plan.context)

watch(() => props.selectedSources, (newSources) => {
  localSources.value = [...newSources]
})

watch(() => props.selectedClusters, (newClusters) => {
  localClusters.value = [...newClusters]
})

watch(() => props.selectedTimePeriod, (newPeriod) => {
  if (newPeriod) localTimePeriod.value = newPeriod
})

watch(() => props.plan.context, (newContext) => {
  localContext.value = newContext
})

const toggleSource = (sourceId: string) => {
  const index = localSources.value.indexOf(sourceId)
  if (index > -1) {
    if (localSources.value.length > 1) {
      localSources.value.splice(index, 1)
    }
  } else {
    localSources.value.push(sourceId)
  }
  emit('updateSources', [...localSources.value])
}

const toggleCluster = (clusterId: string) => {
  const index = localClusters.value.indexOf(clusterId)
  if (index > -1) {
    if (localClusters.value.length > 3) {
      localClusters.value.splice(index, 1)
      emit('updateClusters', [...localClusters.value])
    }
  } else {
    if (localClusters.value.length < 5) {
      localClusters.value.push(clusterId)
      emit('updateClusters', [...localClusters.value])
    }
  }
}

const setTimePeriod = (period: TimePeriod) => {
  localTimePeriod.value = period
  emit('updateTimePeriod', period)
}

const handleContextBlur = () => {
  if (localContext.value !== props.plan.context) {
    emit('updateContext', localContext.value)
  }
}

const isSourceSelected = (sourceId: string) => localSources.value.includes(sourceId)
const isClusterSelected = (clusterId: string) => localClusters.value.includes(clusterId)
const canExecute = computed(() => localSources.value.length > 0 && localClusters.value.length >= 3)

const TIME_PERIODS: { id: TimePeriod; label: string }[] = [
  { id: 'last_7_days', label: 'Last 7 Days' },
  { id: 'last_3_months', label: 'Last 3 Months' },
  { id: 'last_6_months', label: 'Last 6 Months' },
  { id: 'last_year', label: 'Last Year' },
  { id: 'all_time', label: 'All Time' },
]

const clusterColors: Record<string, string> = {
  mint: 'border-mint/40 bg-mint/10 text-mint',
  emerald: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-400',
  red: 'border-red-500/40 bg-red-500/10 text-red-400',
  amber: 'border-amber-500/40 bg-amber-500/10 text-amber-400',
  purple: 'border-purple-500/40 bg-purple-500/10 text-purple-400',
  blue: 'border-blue-500/40 bg-blue-500/10 text-blue-400',
  pink: 'border-pink-500/40 bg-pink-500/10 text-pink-400',
  slate: 'border-slate-500/40 bg-slate-500/10 text-slate-400',
  cyan: 'border-cyan-500/40 bg-cyan-500/10 text-cyan-400',
  orange: 'border-orange-500/40 bg-orange-500/10 text-orange-400',
  indigo: 'border-indigo-500/40 bg-indigo-500/10 text-indigo-400',
  teal: 'border-teal-500/40 bg-teal-500/10 text-teal-400',
}
</script>

<template>
  <div class="h-full flex flex-col overflow-hidden">
    <!-- Scrollable Content -->
    <div class="flex-1 overflow-y-auto p-3 sm:p-4 lg:p-6">
      <div class="max-w-lg lg:max-w-2xl mx-auto space-y-4 lg:space-y-6">
        <!-- Header -->
        <div class="flex items-center gap-2.5 mb-4 lg:mb-6">
          <div class="w-8 h-8 lg:w-10 lg:h-10 rounded-lg lg:rounded-xl bg-mint/10 flex items-center justify-center">
            <Settings2 :size="18" class="text-mint" />
          </div>
          <div>
            <h2 class="text-base lg:text-lg font-semibold text-white">Research Strategy</h2>
            <p class="text-[11px] lg:text-xs text-slate-500">Configure your validation</p>
          </div>
        </div>

        <!-- Query Display -->
        <div>
          <label class="text-[10px] lg:text-xs text-slate-500 uppercase tracking-wider mb-1.5 block">Your Query</label>
          <div class="bg-strata-800/50 rounded-lg px-3 py-2 lg:px-4 lg:py-3 border border-strata-700/50">
            <p class="text-sm lg:text-base text-white font-medium">"{{ query }}"</p>
          </div>
        </div>

        <!-- Context (Editable) -->
        <div>
          <label class="text-[10px] lg:text-xs text-slate-500 uppercase tracking-wider mb-1.5 block">Research Context</label>
          <textarea
            v-model="localContext"
            @blur="handleContextBlur"
            rows="3"
            class="w-full text-xs lg:text-sm text-slate-300 bg-strata-800/30 rounded-lg px-3 py-2 lg:px-4 lg:py-3 border border-strata-700/30 focus:border-strata-600 focus:outline-none resize-none placeholder:text-slate-600 transition-colors"
            placeholder="Add context to enhance your research..."
          />
          <p class="text-[9px] lg:text-[10px] text-slate-600 mt-1">Edit to refine how the research is conducted</p>
        </div>
        
        <!-- Time Period -->
        <div>
           <label class="text-[10px] lg:text-xs text-slate-500 uppercase tracking-wider mb-1.5 block">Time Period</label>
           <div class="flex flex-wrap gap-1.5 lg:gap-2">
              <button
                v-for="period in TIME_PERIODS"
                :key="period.id"
                @click="setTimePeriod(period.id)"
                class="flex items-center gap-1.5 px-2 py-1.5 lg:px-3 lg:py-2 rounded-md lg:rounded-lg border transition-all text-xs lg:text-sm"
                :class="[
                  localTimePeriod === period.id
                    ? 'bg-strata-800 border-mint/40 text-white'
                    : 'bg-strata-900/50 border-strata-700/50 text-slate-500 hover:border-strata-600 hover:text-slate-300'
                ]"
              >
                <Calendar :size="12" class="hidden lg:block" />
                <span>{{ period.label }}</span>
                <Check
                  v-if="localTimePeriod === period.id"
                  :size="10"
                  class="text-mint"
                />
              </button>
           </div>
        </div>

        <!-- Data Sources -->
        <div>
          <div class="flex items-center justify-between mb-2 lg:mb-3">
            <label class="text-[10px] lg:text-xs text-slate-500 uppercase tracking-wider">Data Sources</label>
            <span class="text-[10px] lg:text-xs text-slate-600">{{ localSources.length }} selected</span>
          </div>
          <div class="grid grid-cols-2 lg:grid-cols-4 gap-1.5 lg:gap-2">
            <button
              v-for="source in ALL_DATA_SOURCES"
              :key="source.id"
              @click="toggleSource(source.id)"
              class="flex items-center gap-1.5 lg:gap-2 px-2 py-1.5 lg:px-3 lg:py-2 rounded-md lg:rounded-lg border transition-all text-xs lg:text-sm"
              :class="[
                isSourceSelected(source.id)
                  ? 'bg-strata-800 border-mint/40 text-white'
                  : 'bg-strata-900/50 border-strata-700/50 text-slate-500 hover:border-strata-600 hover:text-slate-300'
              ]"
            >
              <BrandIcons :name="source.icon as any" :size="12" />
              <span class="truncate flex-1 text-left">{{ source.name }}</span>
              <Check
                v-if="isSourceSelected(source.id)"
                :size="10"
                class="text-mint flex-shrink-0"
              />
            </button>
          </div>
        </div>

        <!-- Cluster Selection -->
        <div>
          <div class="flex items-center justify-between mb-2 lg:mb-3">
            <label class="text-[10px] lg:text-xs text-slate-500 uppercase tracking-wider">Result Clusters</label>
            <span class="text-[10px] lg:text-xs text-slate-600">{{ localClusters.length }}/5 (min 3)</span>
          </div>
          <p class="text-[10px] lg:text-xs text-slate-600 mb-2">Choose how to organize findings</p>
          <div class="grid grid-cols-1 lg:grid-cols-2 gap-1.5 lg:gap-2">
            <button
              v-for="cluster in ALL_CLUSTER_OPTIONS"
              :key="cluster.id"
              @click="toggleCluster(cluster.id)"
              class="flex items-center justify-between gap-2 px-2.5 py-2 lg:px-3 lg:py-2.5 rounded-md lg:rounded-lg border transition-all text-left"
              :class="[
                isClusterSelected(cluster.id)
                  ? clusterColors[cluster.color]
                  : 'bg-strata-900/30 border-strata-700/30 text-slate-500 hover:border-strata-600 hover:text-slate-400',
                !isClusterSelected(cluster.id) && localClusters.length >= 5 ? 'opacity-40 cursor-not-allowed' : ''
              ]"
              :disabled="!isClusterSelected(cluster.id) && localClusters.length >= 5"
            >
              <div class="flex-1 min-w-0">
                <span class="text-xs lg:text-sm font-medium block truncate">{{ cluster.name }}</span>
                <span class="text-[10px] lg:text-[11px] opacity-60 hidden lg:block">{{ cluster.description }}</span>
              </div>
              <Check
                v-if="isClusterSelected(cluster.id)"
                :size="12"
                class="flex-shrink-0"
              />
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Action Bar -->
    <div class="flex-shrink-0 border-t border-strata-800/40 p-3 lg:p-4 bg-strata-900/30">
      <div class="max-w-lg lg:max-w-2xl mx-auto flex gap-2 lg:gap-3">
        <button
          @click="emit('cancel')"
          class="flex-1 px-3 py-2 lg:px-4 lg:py-2.5 bg-strata-800/50 hover:bg-strata-700/50 border border-strata-700/40 rounded-md lg:rounded-lg text-slate-400 hover:text-white transition-colors flex items-center justify-center gap-1.5 text-xs lg:text-sm"
        >
          <X :size="14" />
          Cancel
        </button>
        <button
          @click="emit('execute')"
          :disabled="!canExecute"
          class="flex-1 px-3 py-2 lg:px-4 lg:py-2.5 bg-mint hover:bg-mint-dark text-strata-950 font-semibold rounded-md lg:rounded-lg transition-colors flex items-center justify-center gap-1.5 text-xs lg:text-sm disabled:opacity-40 disabled:cursor-not-allowed"
        >
          <Play :size="14" />
          Start Research
        </button>
      </div>
    </div>
  </div>
</template>
