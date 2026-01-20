<script setup lang="ts">
/**
 * SearchLoader - Props-driven loading indicator for search progress
 * 
 * This is a pure presentation component. All state is managed externally
 * via the useSearch() composable and passed in as props.
 */
import type { SourceProgress } from '@/composables/useSearch'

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

// Helpers
function getSourceDef(id: string) {
  return sourceDefinitions[id] || { name: id, icon: '', iconType: 'svg' as const }
}

function getOpacity(index: number, total: number): number {
  if (total <= 1) return 1
  const position = total - 1 - index
  return Math.max(0.5, 1 - (position * 0.12))
}

function getStatusText(progress: SourceProgress): string {
  switch (progress.status) {
    case 'pending': return `Waiting for ${getSourceDef(progress.id).name}`
    case 'searching': return `Searching ${getSourceDef(progress.id).name}`
    case 'complete': return getSourceDef(progress.id).name
    case 'error': return `${getSourceDef(progress.id).name} (error)`
    default: return getSourceDef(progress.id).name
  }
}

// Convert Map to array for rendering - show ALL sources including pending
function getProgressArray(): Array<SourceProgress & { def: ReturnType<typeof getSourceDef> }> {
  const arr = Array.from(props.sourceProgress.values())
    .map(p => ({ ...p, def: getSourceDef(p.id) }))
  return arr
}
</script>

<template>
  <Transition
    enter-active-class="transition-all duration-400 ease-out"
    leave-active-class="transition-all duration-500 ease-in"
    enter-from-class="opacity-0"
    leave-to-class="opacity-0 -translate-y-2"
  >
    <div 
      v-if="isLoading"
      class="py-8 flex justify-center"
    >
      <div class="flex flex-col gap-2 min-w-[180px]">
        <!-- Source Stack -->
        <TransitionGroup
          tag="div"
          class="flex flex-col gap-1.5"
          enter-active-class="transition-all duration-400 ease-out"
          leave-active-class="transition-all duration-300 ease-in"
          enter-from-class="opacity-0 translate-y-2"
          leave-to-class="opacity-0"
          move-class="transition-transform duration-300 ease-out"
        >
          <div
            v-for="(source, index) in getProgressArray()"
            :key="source.id"
            class="flex items-center gap-2 transition-opacity duration-500"
            :style="{ opacity: getOpacity(index, getProgressArray().length) }"
          >
            <!-- Icon (small) -->
            <div class="w-3.5 h-3.5 flex-shrink-0">
              <template v-if="source.def.iconType === 'image'">
                <img
                  :src="source.def.icon"
                  :alt="source.def.name"
                  class="w-full h-full transition-all duration-400"
                  :class="source.status === 'complete' ? '' : 'grayscale opacity-50'"
                />
              </template>
              <template v-else>
                <div
                  class="w-full h-full flex items-center justify-center text-[8px] font-bold transition-all duration-400"
                  :class="source.status === 'complete' ? 'text-orange-500' : 'text-gray-500 opacity-50'"
                >
                  Y
                </div>
              </template>
            </div>

            <!-- Status Text -->
            <span class="text-xs text-tertiary">
              <template v-if="source.status === 'pending'">
                <span class="text-tertiary/60">{{ getStatusText(source) }}</span>
              </template>
              <template v-else-if="source.status === 'searching'">
                <span class="inline-flex items-center gap-1">
                  <span class="inline-flex gap-0.5">
                    <span class="w-1 h-1 bg-tertiary rounded-full animate-pulse" />
                    <span class="w-1 h-1 bg-tertiary rounded-full animate-pulse [animation-delay:150ms]" />
                  </span>
                  <span>{{ getStatusText(source) }}</span>
                </span>
              </template>
              <template v-else>
                <span class="text-secondary">{{ getStatusText(source) }}</span>
              </template>
            </span>
          </div>
        </TransitionGroup>

        <!-- Status Message -->
        <Transition
          enter-active-class="transition-all duration-300 ease-out"
          enter-from-class="opacity-0"
        >
          <div 
            v-if="statusMessage && statusMessage !== 'Complete'" 
            class="text-xs text-secondary mt-1"
          >
            {{ statusMessage }}
          </div>
        </Transition>
      </div>
    </div>
  </Transition>
</template>
