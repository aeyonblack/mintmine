<script setup lang="ts">
/**
 * ExperienceLevelChart - Horizontal stacked bar showing experience breakdown
 * Clean, minimal design with single stacked bar
 */
import { ref, computed } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
} from '@/composables/useChartConfig'
import type { ExperienceLevel } from '@/mocks/audienceMocks'
import type { EChartsOption } from 'echarts'
import { HelpCircle } from 'lucide-vue-next'

const props = defineProps<{
  data: ExperienceLevel[]
  selectedLevels: string[]
}>()

const emit = defineEmits<{
  (e: 'levelToggled', levelId: string): void
}>()

// Help panel state
const showHelp = ref(false)

// Experience level colors (vibrant gradient from light to dark cyan - highly distinguishable)
const levelColors: Record<string, { active: string; inactive: string }> = {
  beginner: {
    active: 'rgba(103, 232, 249, 0.9)',   // Light, bright cyan
    inactive: 'rgba(103, 232, 249, 0.3)',
  },
  intermediate: {
    active: 'rgba(34, 211, 238, 0.95)',   // Medium vibrant cyan
    inactive: 'rgba(34, 211, 238, 0.35)',
  },
  expert: {
    active: 'rgba(8, 145, 178, 1)',       // Darker, deeper cyan - more distinguishable
    inactive: 'rgba(8, 145, 178, 0.4)',
  },
}

// Check if level is selected
function isSelected(levelId: string): boolean {
  return props.selectedLevels.includes(levelId)
}

// Get color for level
function getLevelColor(levelId: string): string {
  const hasSelection = props.selectedLevels.length > 0
  const colors = levelColors[levelId] ?? levelColors.intermediate
  
  if (!hasSelection) return colors?.active ?? '#06b6d4'
  return isSelected(levelId) ? (colors?.active ?? '#06b6d4') : (colors?.inactive ?? 'rgba(6, 182, 212, 0.35)')
}

// Total count
const totalCount = computed(() => {
  return props.data.reduce((acc, d) => acc + d.count, 0)
})

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  
  return {
    ...baseOptions,
    grid: {
      left: 12,
      right: 12,
      top: 8,
      bottom: 8,
      containLabel: true,
    },
    xAxis: {
      type: 'value',
      show: false,
      max: 100,
    },
    yAxis: {
      type: 'category',
      data: ['Experience'],
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { show: false },
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: chartColors.surface,
      borderColor: chartColors.border,
      borderWidth: 1,
      textStyle: {
        color: chartColors.textPrimary,
        fontSize: 12,
      },
      formatter: (params: unknown) => {
        const p = params as { seriesName: string; value: number }
        const level = props.data.find((d) => d.level === p.seriesName)
        if (!level) return ''
        
        return `
          <div style="font-weight: 600; margin-bottom: 8px;">${level.level}</div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Results</span>
            <span style="font-weight: 600;">${level.count.toLocaleString()}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Share</span>
            <span style="font-weight: 600;">${level.percentage}%</span>
          </div>
        `
      },
    },
    series: props.data.map((level) => ({
      name: level.level,
      type: 'bar',
      stack: 'experience',
      data: [level.percentage],
      itemStyle: {
        color: getLevelColor(level.id),
        borderRadius: 0,
        borderColor: isSelected(level.id) ? '#22d3ee' : 'transparent',
        borderWidth: isSelected(level.id) ? 3 : 0,
        shadowBlur: isSelected(level.id) ? 15 : props.selectedLevels.length === 0 ? 8 : 0,
        shadowColor: isSelected(level.id) ? 'rgba(34, 211, 238, 0.6)' : 'rgba(34, 211, 238, 0.3)',
      },
      barWidth: 64,
      emphasis: {
        itemStyle: {
          color: levelColors[level.id]?.active || '#06b6d4',
          shadowBlur: 20,
          shadowColor: 'rgba(34, 211, 238, 0.7)',
        },
      },
    })),
  }
})

function handleChartClick(params: unknown) {
  const p = params as { seriesName?: string }
  if (p.seriesName) {
    const level = props.data.find((d) => d.level === p.seriesName)
    if (level) {
      emit('levelToggled', level.id)
    }
  }
}
</script>

<template>
  <div class="experience-level-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-2">
        <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
          Experience Levels
        </h3>
        <button
          @click="showHelp = true"
          class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
          aria-label="Learn more about this chart"
        >
          <HelpCircle :size="14" />
        </button>
      </div>
      
      <div class="text-right">
        <div class="text-lg font-bold text-primary">
          {{ totalCount.toLocaleString() }}
        </div>
        <div class="text-[10px] text-tertiary uppercase tracking-wider">
          Analyzed
        </div>
      </div>
    </div>
    
    <!-- Stacked bar chart -->
    <BaseChart
      :option="chartOption"
      height="100px"
      @click="handleChartClick"
    />
    
    <!-- Legend -->
    <div class="flex items-center justify-center gap-6 mt-4">
      <button
        v-for="level in data"
        :key="level.id"
        @click="emit('levelToggled', level.id)"
        class="flex items-center gap-2 px-4 py-2 rounded-xl transition-all hover:bg-strata-800"
        :class="[
          isSelected(level.id) ? 'ring-2 ring-cyan-400/60 bg-strata-800/50 shadow-lg shadow-cyan-500/20' : '',
          selectedLevels.length > 0 && !isSelected(level.id) ? 'opacity-40' : 'opacity-100'
        ]"
      >
        <div
          class="w-3.5 h-3.5 rounded"
          :style="{
            backgroundColor: getLevelColor(level.id),
            boxShadow: isSelected(level.id) ? '0 0 12px rgba(34, 211, 238, 0.5)' : 'none'
          }"
        />
        <span
          class="text-sm font-medium transition-all"
          :class="isSelected(level.id) ? 'text-cyan-400' : 'text-secondary'"
        >
          {{ level.level }}
        </span>
        <span class="text-xs text-tertiary font-semibold">({{ level.percentage }}%)</span>
      </button>
    </div>
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Experience Levels"
      description="Shows the distribution of user experience based on language patterns, terminology complexity, and question sophistication."
      :how-to-use="[
        'Click any segment or legend item to filter',
        'Beginners often ask how-to questions',
        'Experts discuss advanced topics and edge cases',
        'Intermediate users show mixed patterns'
      ]"
      data-source="Experience is inferred from vocabulary complexity, question depth, and technical terminology usage."
      @close="showHelp = false"
    />
  </div>
</template>
