<script setup lang="ts">
/**
 * SearchLoader v4 - Enhanced with typewriter animation and mint color progress
 *
 * Features:
 * - Typewriter animation for quirky action words
 * - Sequential left-to-right icon completion animations
 * - Mint color shades for progress animation
 * - Larger, more readable text
 */
import { computed, ref, watch } from 'vue'
import type { SourceProgress } from '@/composables/useSearch'
import HeartbeatTypewriter from '@/components/ui/HeartbeatTypewriter.vue'

// Import source icons
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import AppStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import GooglePlayIcon from '@/assets/google-play-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'

const props = defineProps<{
  isLoading: boolean
  sourceProgress: Map<string, SourceProgress>
  statusMessage?: string
}>()

// Source display metadata
const sourceDefinitions: Record<string, { name: string; icon: string; iconType: 'image' | 'svg' }> = {
  reddit: { name: 'Reddit', icon: RedditIcon, iconType: 'image' },
  hackernews: { name: 'Hacker News', icon: 'hn', iconType: 'svg' },
  producthunt: { name: 'Product Hunt', icon: ProductHuntIcon, iconType: 'image' },
  appstore: { name: 'App Store', icon: AppStoreIcon, iconType: 'image' },
  googleplay: { name: 'Google Play', icon: GooglePlayIcon, iconType: 'image' },
}

function getSourceDef(id: string) {
  return sourceDefinitions[id] || { name: id, icon: '', iconType: 'svg' as const }
}

// Track completion order for sequential animations
const completionOrder = ref<Map<string, number>>(new Map())
let completionCounter = 0

watch(() => props.sourceProgress, (newProgress) => {
  newProgress.forEach((source, id) => {
    if (source.status === 'complete' && !completionOrder.value.has(id)) {
      completionOrder.value.set(id, completionCounter++)
    }
  })
}, { deep: true })

// Reset completion order when search starts
watch(() => props.isLoading, (isLoading) => {
  if (isLoading) {
    completionOrder.value.clear()
    completionCounter = 0
  }
})

// Computed array of sources for reactive rendering with sequential delays
const sources = computed(() => {
  return Array.from(props.sourceProgress.values()).map((s, index) => ({
    ...s,
    def: getSourceDef(s.id),
    completionDelay: completionOrder.value.get(s.id) ?? 0
  }))
})

</script>

<template>
  <Transition
    enter-active-class="transition-opacity duration-200 ease-out"
    leave-active-class="transition-opacity duration-300 ease-in"
    enter-from-class="opacity-0"
    leave-to-class="opacity-0"
  >
    <div v-if="isLoading" class="py-12">
      <!-- Main Container -->
      <div class="max-w-md mx-auto">
        <!-- Quirky Status Message with Heartbeat -->
        <div class="text-center mb-8">
          <HeartbeatTypewriter />
        </div>

        <!-- Sources Grid - Adaptive centering -->
        <div class="flex flex-wrap justify-center gap-4">
          <TransitionGroup
            enter-active-class="transition-all duration-300 ease-out"
            leave-active-class="transition-all duration-200 ease-in"
            enter-from-class="opacity-0 scale-95"
            leave-to-class="opacity-0 scale-95"
          >
            <div
              v-for="source in sources"
              :key="source.id"
              class="relative flex flex-col items-center gap-3 p-4 rounded-xl transition-all ease-out w-28 sm:w-32"
              :class="{
                'bg-strata-800/30': source.status === 'searching',
                'bg-strata-800/50': source.status === 'complete',
                'bg-rose-500/10': source.status === 'error',
                'duration-700': source.status !== 'complete',
                'duration-300': source.status === 'complete'
              }"
              :style="source.status === 'complete' ? { transitionDelay: `${source.completionDelay * 80}ms` } : {}"
            >
              <!-- Icon Container -->
              <div class="relative">
                <!-- Icon -->
                <div
                  class="w-12 h-12 flex items-center justify-center transition-all duration-500"
                  :class="{
                    'opacity-40 grayscale': source.status === 'pending',
                    'opacity-100': source.status !== 'pending'
                  }"
                >
                  <template v-if="source.def.iconType === 'image'">
                    <img
                      :src="source.def.icon"
                      :alt="source.def.name"
                      class="w-full h-full object-contain transition-all ease-out"
                      :class="{
                        'grayscale brightness-50': source.status !== 'complete',
                        'grayscale-0 brightness-100': source.status === 'complete',
                        'duration-700': source.status !== 'complete',
                        'duration-300': source.status === 'complete'
                      }"
                      :style="source.status === 'complete' ? { transitionDelay: `${source.completionDelay * 80}ms` } : {}"
                    />
                  </template>
                  <template v-else>
                    <div
                      class="w-full h-full flex items-center justify-center text-lg font-bold rounded-lg transition-all ease-out"
                      :class="{
                        'bg-orange-500/20 text-orange-500/50': source.status !== 'complete',
                        'bg-orange-500/30 text-orange-500': source.status === 'complete',
                        'duration-700': source.status !== 'complete',
                        'duration-300': source.status === 'complete'
                      }"
                      :style="source.status === 'complete' ? { transitionDelay: `${source.completionDelay * 80}ms` } : {}"
                    >
                      Y
                    </div>
                  </template>
                </div>

                <!-- Searching Spinner (only when actively searching) -->
                <Transition
                  enter-active-class="transition-opacity duration-200"
                  leave-active-class="transition-opacity duration-300"
                  enter-from-class="opacity-0"
                  leave-to-class="opacity-0"
                >
                  <div
                    v-if="source.status === 'searching'"
                    class="absolute inset-0 flex items-center justify-center"
                  >
                    <div class="w-14 h-14 border-2 border-mint/30 border-t-mint rounded-full animate-spin" />
                  </div>
                </Transition>
              </div>

              <!-- Source Name -->
              <div class="text-xs font-medium text-secondary text-center w-full">
                {{ source.def.name }}
              </div>
            </div>
          </TransitionGroup>
        </div>
      </div>
    </div>
  </Transition>
</template>
