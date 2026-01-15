<script setup lang="ts">
import { computed } from 'vue'
import { Bookmark, Layout, Share2, X } from 'lucide-vue-next'

const props = defineProps<{
  open: boolean
  windowWidth: number
  canvasWidth: number
  tabs: Array<{ id: string; label: string }>
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'save'): void
  (e: 'share'): void
}>()

const activeTab = defineModel<string>('activeTab', { required: true })

const activeLabel = computed(() => {
  return props.tabs.find((tab) => tab.id === activeTab.value)?.label ?? ''
})
</script>

<template>
  <Teleport to="body">
    <!-- Desktop: Slide from right (≥ 1280px) -->
    <Transition
      enter-active-class="transition-all duration-500 ease-out"
      leave-active-class="transition-all duration-300 ease-out"
      enter-from-class="opacity-0 translate-x-8"
      leave-to-class="opacity-0 translate-x-8"
    >
      <div
        v-if="props.open && props.windowWidth >= 1280"
        class="fixed top-0 right-0 h-screen transition-all duration-500 ease-out z-50 p-3"
        :style="{ width: `${props.canvasWidth}vw` }"
      >
        <div
          class="bg-strata-900 rounded-3xl shadow-2xl shadow-black/20 h-full flex flex-col border border-base"
        >
          <!-- Canvas Header -->
          <div class="border-b border-subtle px-6 py-4 flex items-center justify-between flex-shrink-0">
            <div class="flex items-center gap-2">
              <Layout :size="18" class="text-primary" />
              <h2 class="text-lg font-medium text-primary">Canvas</h2>
            </div>
            <div class="flex items-center gap-2">
              <button
                @click="emit('save')"
                class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary"
                aria-label="Save canvas"
              >
                <Bookmark :size="16" />
              </button>
              <button
                @click="emit('share')"
                class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary"
                aria-label="Share canvas"
              >
                <Share2 :size="16" />
              </button>
              <button
                @click="emit('close')"
                class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary"
                aria-label="Close canvas"
              >
                <X :size="18" />
              </button>
            </div>
          </div>

          <!-- Canvas Content -->
          <div class="p-6 overflow-y-hidden flex-1">
            <div class="sticky top-0 bg-strata-900/90 backdrop-blur-md pb-3 z-10">
              <div class="pb-1">
                <div class="flex items-center justify-center gap-2 overflow-x-auto scrollbar-hide">
                  <button
                    v-for="tab in props.tabs"
                    :key="tab.id"
                    @click="activeTab = tab.id"
                    class="relative px-3 pt-1 pb-2 text-[9px] font-semibold transition-all whitespace-nowrap"
                    :class="
                      activeTab === tab.id
                        ? 'text-primary'
                        : 'text-secondary hover:text-primary'
                    "
                  >
                    {{ tab.label }}
                    <span
                      v-if="activeTab === tab.id"
                      class="absolute bottom-0 left-1/2 h-0.5 w-5 -translate-x-1/2 rounded-full bg-mint"
                    ></span>
                  </button>
                </div>
              </div>
            </div>

            <div class="pt-8">
              <h1 class="text-2xl font-semibold text-primary">{{ activeLabel }}</h1>
            </div>
          </div>
        </div>
      </div>
    </Transition>

    <!-- Mobile/Tablet: Full screen overlay (< 1280px) -->
    <Transition
      enter-active-class="transition-all duration-300 ease-out"
      leave-active-class="transition-all duration-300 ease-out"
      enter-from-class="opacity-0 translate-y-full"
      leave-to-class="opacity-0 translate-y-full"
    >
      <div
        v-if="props.open && props.windowWidth < 1280"
        class="fixed inset-0 z-50 bg-strata-900 flex flex-col"
      >
        <!-- Canvas Header -->
        <div class="border-b border-subtle px-4 py-3 flex items-center justify-between flex-shrink-0 safe-top">
          <div class="flex items-center gap-2">
            <Layout :size="16" class="text-primary" />
            <h2 class="text-base font-medium text-primary">Canvas</h2>
          </div>
          <div class="flex items-center gap-2">
            <button
              @click="emit('save')"
              class="w-10 h-10 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary active:scale-95"
              aria-label="Save canvas"
            >
              <Bookmark :size="18" />
            </button>
            <button
              @click="emit('share')"
              class="w-10 h-10 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary active:scale-95"
              aria-label="Share canvas"
            >
              <Share2 :size="18" />
            </button>
            <button
              @click="emit('close')"
              class="w-10 h-10 rounded-lg hover:bg-strata-800 flex items-center justify-center transition-all text-secondary hover:text-primary active:scale-95"
              aria-label="Close canvas"
            >
              <X :size="20" />
            </button>
          </div>
        </div>

        <!-- Canvas Content -->
        <div class="p-4 overflow-y-hidden flex-1 safe-bottom">
          <div class="sticky top-0 bg-strata-900/90 backdrop-blur-md pb-3 z-10">
            <div class="pb-1">
              <div class="flex items-center justify-center gap-2 overflow-x-auto scrollbar-hide">
                <button
                  v-for="tab in props.tabs"
                  :key="tab.id"
                  @click="activeTab = tab.id"
                  class="relative px-3 pt-1 pb-2 text-[9px] font-semibold transition-all whitespace-nowrap"
                  :class="
                    activeTab === tab.id
                      ? 'text-primary'
                      : 'text-secondary hover:text-primary'
                  "
                >
                  {{ tab.label }}
                  <span
                    v-if="activeTab === tab.id"
                    class="absolute bottom-0 left-1/2 h-0.5 w-5 -translate-x-1/2 rounded-full bg-mint"
                  ></span>
                </button>
              </div>
            </div>
          </div>

          <div class="pt-6">
            <h1 class="text-xl font-semibold text-primary">{{ activeLabel }}</h1>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>
