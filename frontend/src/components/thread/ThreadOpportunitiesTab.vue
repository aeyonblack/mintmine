<script setup lang="ts">
/**
 * ThreadOpportunitiesTab - Potential leads and opportunities
 *
 * Shows users with buying signals, pain points, and engagement indicators.
 * Uses 10-block signal strength visualization with color coding.
 */
import { computed } from 'vue'
import AuthorAvatar from './AuthorAvatar.vue'
import type { ThreadLead } from '@/types/threadInsights'
import type { ThreadSource } from '@/types/thread'

const props = defineProps<{
  leads: ThreadLead[]
  source: ThreadSource
}>()

// Signal strength color based on value (1-10)
function getSignalColor(strength: number): string {
  if (strength >= 7) return '#22c55e' // Mint/lime green (high)
  if (strength >= 4) return '#f59e0b' // Amber (medium)
  return '#ef4444' // Red (low)
}

// Signal strength label
function getSignalLabel(strength: number): string {
  if (strength >= 7) return 'High'
  if (strength >= 4) return 'Medium'
  return 'Low'
}

// Sorted leads by signal strength (highest first)
const sortedLeads = computed(() => {
  return [...props.leads].sort((a, b) => b.signalStrength - a.signalStrength)
})
</script>

<template>
  <div class="thread-opportunities-tab space-y-4 forum-font">
    <h3 class="text-xs font-semibold uppercase tracking-wide text-tertiary mb-4">
      Potential Leads
      <span class="text-muted ml-1">({{ leads.length }})</span>
    </h3>

    <!-- Leads List -->
    <div v-if="sortedLeads.length > 0" class="space-y-4">
      <div
        v-for="lead in sortedLeads"
        :key="lead.id"
        class="bg-strata-800/30 rounded-xl p-4 border-strata-700/50 hover:border-strata-600/50 transition-colors"
      >
        <!-- Header Row -->
        <div class="flex items-center gap-3 mb-3">
          <AuthorAvatar :author="lead.author" size="md" :source="source" />
          <div class="flex-1 min-w-0">
            <div class="text-sm font-medium text-primary truncate">{{ lead.author }}</div>
            <div class="text-[10px] text-tertiary">Potential lead</div>
          </div>
        </div>

        <!-- Comment Snippet -->
        <div class="rounded-lg p-3 mb-3">
          <p class="text-xs text-secondary leading-relaxed line-clamp-3 italic">
            "{{ lead.commentSnippet }}"
          </p>
        </div>

        <!-- Pain Point -->
        <div class="mb-4">
          <div class="text-[10px] text-tertiary uppercase tracking-wide mb-1">Pain Point</div>
          <p class="text-xs text-secondary leading-relaxed">{{ lead.painPoint }}</p>
        </div>

        <!-- Signal Strength -->
        <div>
          <div class="flex items-center justify-between mb-1.5">
            <span class="text-[10px] text-tertiary uppercase tracking-wide">Buying Signal</span>
            <span
              class="text-[10px] font-semibold"
              :style="{ color: getSignalColor(lead.signalStrength) }"
            >
              {{ getSignalLabel(lead.signalStrength) }} ({{ lead.signalStrength }}/10)
            </span>
          </div>

          <!-- 10 Block Indicator -->
          <div class="flex gap-1">
            <div
              v-for="i in 10"
              :key="i"
              class="h-5 w-5 rounded-md transition-colors"
              :style="{
                backgroundColor:
                  i <= lead.signalStrength
                    ? getSignalColor(lead.signalStrength)
                    : 'rgba(100, 116, 139, 0.2)',
              }"
            ></div>
          </div>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else class="text-center py-12">
      <div
        class="w-12 h-12 rounded-full bg-strata-800 flex items-center justify-center mx-auto mb-4"
      >
        <svg class="w-5 h-5 text-tertiary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
          />
        </svg>
      </div>
      <p class="text-sm text-secondary font-medium mb-1">No leads detected</p>
      <p class="text-xs text-tertiary">
        AI analysis didn't find clear buying signals in this thread
      </p>
    </div>
  </div>
</template>

<style scoped>
.forum-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  font-size: 0.9em;
  letter-spacing: -0.01em;
}
</style>
