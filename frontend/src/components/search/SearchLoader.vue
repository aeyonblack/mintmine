<script setup lang="ts">
/**
 * SearchLoader - Minimal, stacked loading indicator for search progress
 * Sources appear progressively in a vertical stack with subtle fade effects
 */
import { ref, computed, watch, onUnmounted } from 'vue'

// Import source icons
import RedditIcon from '@/assets/reddit-color-svgrepo-com.svg'
import AppStoreIcon from '@/assets/apple-app-store-svgrepo-com.svg'
import GooglePlayIcon from '@/assets/google-play-svgrepo-com.svg'
import ProductHuntIcon from '@/assets/product-hunt-vertical-logo-red.png'

interface SourceState {
  id: string
  name: string
  icon: string
  iconType: 'image' | 'svg'
  status: 'searching' | 'complete'
  order: number
}

const props = defineProps<{
  isLoading: boolean
  selectedSources: string[]
}>()

const emit = defineEmits<{
  (e: 'complete'): void
}>()

// Source definitions
const sourceDefinitions: Record<string, { name: string; icon: string; iconType: 'image' | 'svg' }> = {
  reddit: { name: 'Reddit', icon: RedditIcon, iconType: 'image' },
  hackernews: { name: 'Hacker News', icon: 'hn', iconType: 'svg' },
  producthunt: { name: 'Product Hunt', icon: ProductHuntIcon, iconType: 'image' },
  appstore: { name: 'App Store', icon: AppStoreIcon, iconType: 'image' },
  googleplay: { name: 'Google Play', icon: GooglePlayIcon, iconType: 'image' },
}

// Visible sources (appear progressively)
const visibleSources = ref<SourceState[]>([])
const allComplete = ref(false)

// Timeouts for cleanup
let timeouts: ReturnType<typeof setTimeout>[] = []

function startLoading() {
  visibleSources.value = []
  allComplete.value = false
  
  const sources = [...props.selectedSources]
  const totalDuration = 10000 // ~10 seconds total
  const perSourceDelay = totalDuration / (sources.length + 1)
  
  // Stagger source appearance and completion
  sources.forEach((sourceId, index) => {
    const def = sourceDefinitions[sourceId]
    if (!def) return
    
    // Source appears (starts searching)
    const appearDelay = 300 + (index * perSourceDelay * 0.4)
    timeouts.push(setTimeout(() => {
      visibleSources.value = [
        ...visibleSources.value,
        {
          id: sourceId,
          name: def.name,
          icon: def.icon,
          iconType: def.iconType,
          status: 'searching',
          order: index,
        }
      ]
    }, appearDelay))
    
    // Source completes
    const completeDelay = appearDelay + perSourceDelay * 0.8 + (Math.random() * 800)
    timeouts.push(setTimeout(() => {
      visibleSources.value = visibleSources.value.map(s => 
        s.id === sourceId ? { ...s, status: 'complete' } : s
      )
      
      // Check if all complete
      const allDone = visibleSources.value.length === sources.length &&
                      visibleSources.value.every(s => s.status === 'complete')
      if (allDone) {
        allComplete.value = true
        timeouts.push(setTimeout(() => emit('complete'), 800))
      }
    }, completeDelay))
  })
}

function cleanup() {
  timeouts.forEach(t => clearTimeout(t))
  timeouts = []
}

// Stack opacity - older items (higher in stack) fade slightly
function getOpacity(index: number): number {
  const total = visibleSources.value.length
  if (total <= 1) return 1
  // Most recent at bottom has full opacity, older items fade to 0.4
  const position = total - 1 - index
  return Math.max(0.4, 1 - (position * 0.15))
}

watch(() => props.isLoading, (newVal) => {
  if (newVal) {
    startLoading()
  } else {
    cleanup()
  }
}, { immediate: true })

onUnmounted(cleanup)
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
            v-for="(source, index) in visibleSources"
            :key="source.id"
            class="flex items-center gap-2 transition-opacity duration-500"
            :style="{ opacity: getOpacity(index) }"
          >
            <!-- Icon (small) -->
            <div class="w-3.5 h-3.5 flex-shrink-0">
              <template v-if="source.iconType === 'image'">
                <img
                  :src="source.icon"
                  :alt="source.name"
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
              <template v-if="source.status === 'searching'">
                <span class="inline-flex items-center gap-1">
                  <span class="inline-flex gap-0.5">
                    <span class="w-1 h-1 bg-tertiary rounded-full animate-pulse" />
                    <span class="w-1 h-1 bg-tertiary rounded-full animate-pulse [animation-delay:150ms]" />
                  </span>
                  <span>Searching {{ source.name }}</span>
                </span>
              </template>
              <template v-else>
                <span class="text-secondary">{{ source.name }}</span>
              </template>
            </span>
          </div>
        </TransitionGroup>

        <!-- Completion indicator -->
        <Transition
          enter-active-class="transition-all duration-300 ease-out"
          enter-from-class="opacity-0"
        >
          <div v-if="allComplete" class="text-xs text-secondary mt-1">
            Preparing results...
          </div>
        </Transition>
      </div>
    </div>
  </Transition>
</template>
