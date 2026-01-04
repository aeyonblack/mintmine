<script setup lang="ts">
import { Check } from 'lucide-vue-next'
import BrandIcons from './BrandIcons.vue'
import type { SourceSummary } from '@/types/validate'

defineProps<{
  query: string
  progress: number
  sources: SourceSummary[]
  currentSource: string
  selectedSources?: string[]
}>()
</script>

<template>
  <div class="h-full flex flex-col items-center justify-center p-6 lg:p-8 overflow-y-auto">
    <div class="w-full max-w-md mx-auto flex flex-col items-center">
      <!-- Spinner -->
      <div class="relative w-28 h-28 lg:w-32 lg:h-32 mb-6">
        <div class="absolute inset-0 border-4 border-strata-700 rounded-full"></div>
        <div
          class="absolute inset-0 border-4 border-mint border-t-transparent rounded-full animate-spin"
        ></div>
        <div class="absolute inset-0 flex items-center justify-center">
          <span class="text-xl lg:text-2xl font-bold text-white">{{ Math.round(progress) }}%</span>
        </div>
      </div>

      <!-- Query -->
      <div class="text-center mb-6">
        <h2 class="text-xl lg:text-2xl font-bold text-white mb-2">Scanning Sources...</h2>
        <p class="text-slate-400 text-sm lg:text-base">
          Looking for demand signals for
          <span class="text-mint font-medium">"{{ query }}"</span>
        </p>
      </div>

      <!-- Progress bar -->
      <div class="w-full mb-6">
        <div class="h-2 bg-strata-800 rounded-full overflow-hidden">
          <div
            class="h-full bg-gradient-to-r from-mint to-emerald-400 rounded-full transition-all duration-300 ease-out"
            :style="{ width: `${progress}%` }"
          ></div>
        </div>
      </div>

      <!-- Scanned sources -->
      <div class="w-full space-y-2">
        <div
          v-for="source in sources"
          :key="source.name"
          class="flex items-center justify-between px-3 py-2.5 bg-strata-900/50 border border-strata-700/50 rounded-lg animate-slide-in"
        >
          <div class="flex items-center gap-2.5">
            <div class="w-7 h-7 bg-strata-800 rounded-md flex items-center justify-center">
              <BrandIcons :name="source.icon as any" :size="14" />
            </div>
            <span class="text-white text-sm font-medium">{{ source.name }}</span>
          </div>
          <div class="flex items-center gap-2">
            <span class="text-slate-500 text-xs">{{ source.count }} posts</span>
            <div class="w-4 h-4 bg-mint/20 rounded-full flex items-center justify-center">
              <Check :size="10" class="text-mint" />
            </div>
          </div>
        </div>

        <!-- Current scanning indicator -->
        <div
          v-if="currentSource && progress < 100"
          class="flex items-center gap-2.5 px-3 py-2.5 text-slate-400"
        >
          <div class="w-3 h-3 border-2 border-slate-500 border-t-mint rounded-full animate-spin"></div>
          <span class="text-xs">{{ currentSource }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.animate-slide-in {
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(-10px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}
</style>
