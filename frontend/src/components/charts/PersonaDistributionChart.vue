<script setup lang="ts">
/**
 * PersonaDistributionChart - Horizontal bar chart showing user persona breakdown
 * Flat purple bars with icons, consistent with Source Distribution styling
 */
import { ref, computed } from 'vue'
import BaseChart from './BaseChart.vue'
import ChartHelpPanel from './ChartHelpPanel.vue'
import {
  chartColors,
  getBaseChartOptions,
} from '@/composables/useChartConfig'
import type { Persona } from '@/mocks/audienceMocks'
import type { EChartsOption } from 'echarts'
import { HelpCircle, Users, Code, Rocket, Layout, Palette, Megaphone, Briefcase, CircleUserRound } from 'lucide-vue-next'

// Persona icon mapping
const personaIcons: Record<string, typeof Users> = {
  developer: Code,
  founder: Rocket,
  pm: Layout,
  designer: Palette,
  marketer: Megaphone,
  freelancer: Briefcase,
  other: CircleUserRound,
}

const props = defineProps<{
  data: Persona[]
  selectedPersonas: string[]
}>()

const emit = defineEmits<{
  (e: 'personaToggled', personaId: string): void
}>()

// Help panel state
const showHelp = ref(false)

// Calculate totals
const totals = computed(() => {
  const total = props.data.reduce((acc, p) => acc + p.count, 0)
  return { total }
})

// Check if persona is selected
function isSelected(personaId: string): boolean {
  return props.selectedPersonas.includes(personaId)
}

// Get icon component for persona
function getPersonaIcon(personaId: string) {
  return personaIcons[personaId] || Users
}

const chartOption = computed<EChartsOption>(() => {
  const baseOptions = getBaseChartOptions()
  
  // Sort by count descending
  const sortedData = [...props.data].sort((a, b) => b.count - a.count)
  const maxCount = Math.max(...sortedData.map((d) => d.count))
  
  return {
    ...baseOptions,
    grid: {
      left: 130,
      right: 70,
      top: 8,
      bottom: 8,
      containLabel: false,
    },
    xAxis: {
      type: 'value',
      show: false,
      max: maxCount * 1.12,
    },
    yAxis: {
      type: 'category',
      data: sortedData.map((d) => d.name),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { show: false },
      inverse: true,
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: chartColors.surface,
      borderColor: chartColors.border,
      borderWidth: 1,
      textStyle: {
        color: chartColors.textPrimary,
        fontSize: 12,
      },
      formatter: (params: unknown) => {
        const p = params as Array<{ name: string; value: number }>
        if (!Array.isArray(p) || !p[0]) return ''
        const firstItem = p[0]
        const persona = sortedData.find((s) => s.name === firstItem.name)
        if (!persona) return ''
        
        return `
          <div style="font-weight: 600; margin-bottom: 8px;">${persona.name}</div>
          <div style="color: ${chartColors.textMuted}; font-size: 11px; margin-bottom: 8px;">${persona.description}</div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Results</span>
            <span style="font-weight: 600;">${persona.count.toLocaleString()}</span>
          </div>
          <div style="display: flex; justify-content: space-between; gap: 24px;">
            <span style="color: ${chartColors.textSecondary};">Share</span>
            <span style="font-weight: 600;">${persona.percentage}%</span>
          </div>
        `
      },
    },
    series: [
      {
        type: 'bar',
        data: sortedData.map((d) => ({
          value: d.count,
          itemStyle: {
            // Vibrant cyan with glow
            color: isSelected(d.id)
              ? 'rgba(34, 211, 238, 1)'
              : props.selectedPersonas.length === 0
                ? 'rgba(34, 211, 238, 0.85)'
                : 'rgba(34, 211, 238, 0.3)',
            borderRadius: 0,
            borderColor: isSelected(d.id) ? '#22d3ee' : 'transparent',
            borderWidth: isSelected(d.id) ? 2 : 0,
            shadowBlur: isSelected(d.id) ? 20 : props.selectedPersonas.length === 0 ? 12 : 0,
            shadowColor: isSelected(d.id) ? 'rgba(34, 211, 238, 0.6)' : 'rgba(34, 211, 238, 0.3)',
          },
        })),
        barWidth: 24,
        label: {
          show: true,
          position: 'right',
          color: chartColors.textSecondary,
          fontSize: 12,
          fontWeight: 500,
          formatter: (params: { dataIndex: number }) => {
            const persona = sortedData[params.dataIndex]
            return persona ? `${persona.count.toLocaleString()}` : ''
          },
        },
        emphasis: {
          itemStyle: {
            color: '#22d3ee',
            shadowBlur: 25,
            shadowColor: 'rgba(34, 211, 238, 0.7)',
          },
        },
      },
    ],
  }
})

function handleChartClick(params: unknown) {
  const p = params as { name?: string }
  if (p.name) {
    const persona = props.data.find((s) => s.name === p.name)
    if (persona) {
      emit('personaToggled', persona.id)
    }
  }
}

// Sort data for icon display
const sortedPersonas = computed(() => {
  return [...props.data].sort((a, b) => b.count - a.count)
})
</script>

<template>
  <div class="persona-distribution-chart">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <div class="flex items-center gap-2">
          <h3 class="text-sm font-semibold text-primary uppercase tracking-wide">
            Audience Personas
          </h3>
          <button
            @click="showHelp = true"
            class="w-5 h-5 rounded-full flex items-center justify-center text-tertiary hover:text-secondary hover:bg-strata-800 transition-all"
            aria-label="Learn more about this chart"
          >
            <HelpCircle :size="14" />
          </button>
        </div>
        <p class="text-xs text-tertiary mt-1">
          Click to filter by user type
        </p>
      </div>
      
      <!-- Total stat -->
      <div class="text-right">
        <div class="text-2xl font-bold text-primary">
          {{ totals.total.toLocaleString() }}
        </div>
        <div class="text-[10px] text-tertiary uppercase tracking-wider">
          Total Users
        </div>
      </div>
    </div>
    
    <!-- Chart with icons overlay -->
    <div class="relative">
      <!-- Persona icons column -->
      <div class="absolute left-0 top-2 bottom-2 w-[120px] flex flex-col justify-around">
        <div
          v-for="persona in sortedPersonas"
          :key="persona.id"
          class="flex items-center gap-3 h-[24px] cursor-pointer transition-all hover:opacity-80"
          :class="[
            isSelected(persona.id) ? 'opacity-100' : selectedPersonas.length > 0 ? 'opacity-40' : 'opacity-100'
          ]"
          @click="emit('personaToggled', persona.id)"
        >
          <!-- Persona icon -->
          <component
            :is="getPersonaIcon(persona.id)"
            :size="18"
            class="flex-shrink-0 transition-all"
            :class="[
              isSelected(persona.id) ? 'text-cyan-400 drop-shadow-[0_0_8px_rgba(34,211,238,0.6)]' : 'text-secondary',
              { 'grayscale': selectedPersonas.length > 0 && !isSelected(persona.id) }
            ]"
          />
          <!-- Persona name -->
          <span
            class="text-xs font-medium truncate transition-all"
            :class="[
              isSelected(persona.id) ? 'text-cyan-400 drop-shadow-[0_0_8px_rgba(34,211,238,0.5)]' : 'text-secondary'
            ]"
          >
            {{ persona.name }}
          </span>
        </div>
      </div>
      
      <!-- Chart -->
      <BaseChart
        :option="chartOption"
        :height="`${Math.max(160, props.data.length * 32)}px`"
        @click="handleChartClick"
      />
    </div>
    
    <!-- Help Panel -->
    <ChartHelpPanel
      :open="showHelp"
      title="Audience Personas"
      description="This chart shows the distribution of user types discussing your topic. Personas are inferred from subreddit participation, self-identification phrases, and language patterns."
      :how-to-use="[
        'Click any bar or icon to filter results to that persona',
        'Selected personas glow purple to indicate active filter',
        'Hover to see persona description and detailed metrics',
        'Multiple personas can be selected for comparison'
      ]"
      data-source="Personas are identified using NLP analysis of post content, subreddit context, and common role identifiers."
      @close="showHelp = false"
    />
  </div>
</template>
