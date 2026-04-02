<script setup lang="ts">
/**
 * ChartHelpPanel - Sliding panel with chart documentation
 * Explains what a chart shows, how to interact with it, and what data it uses
 */
import { X } from 'lucide-vue-next'

defineProps<{
  open: boolean
  title: string
  description: string
  howToUse: string[]
  dataSource: string
}>()

const emit = defineEmits<{
  (e: 'close'): void
}>()
</script>

<template>
  <Teleport to="body">
    <!-- Backdrop -->
    <Transition
      enter-active-class="transition-opacity duration-200"
      leave-active-class="transition-opacity duration-150"
      enter-from-class="opacity-0"
      leave-to-class="opacity-0"
    >
      <div
        v-if="open"
        class="fixed inset-0 bg-black/50 backdrop-blur-sm z-[60]"
        @click="emit('close')"
      />
    </Transition>

    <!-- Panel -->
    <Transition
      enter-active-class="transition-transform duration-300 ease-out"
      leave-active-class="transition-transform duration-200 ease-in"
      enter-from-class="translate-x-full"
      leave-to-class="translate-x-full"
    >
      <div
        v-if="open"
        class="fixed top-0 right-0 z-[61] flex h-full w-full max-w-md flex-col border-l border-secondary bg-surface"
      >
        <!-- Header -->
        <div class="flex items-center justify-between px-6 py-5 border-b border-subtle">
          <h2 class="text-lg mono-font font-semibold text-primary">{{ title }}</h2>
          <button
            @click="emit('close')"
            class="w-8 h-8 rounded-lg hover:bg-strata-800 flex items-center justify-center text-secondary hover:text-primary transition-colors"
          >
            <X :size="18" />
          </button>
        </div>

        <!-- Content -->
        <div class="flex-1 overflow-y-auto p-6 space-y-6 mono-font">
          <!-- Description -->
          <div>
            <h3 class="mb-3 text-sm font-bold uppercase tracking-wider text-primary">
              What This Shows
            </h3>
            <p class="text-sm leading-relaxed">
              {{ description }}
            </p>
          </div>

          <!-- How to Use -->
          <div>
            <h3 class="mb-3 text-sm font-bold uppercase tracking-wider text-primary">
              How to Interact
            </h3>
            <ul class="space-y-2">
              <li
                v-for="(tip, index) in howToUse"
                :key="index"
                class="flex items-start gap-3 text-sm"
              >
                <span
                  class="mt-0.5 flex h-5 w-5 flex-shrink-0 items-center justify-center rounded-full bg-info-900/25 text-xs font-medium text-info-200"
                >
                  {{ index + 1 }}
                </span>
                <span>{{ tip }}</span>
              </li>
            </ul>
          </div>

          <!-- Data Source -->
          <div>
            <h3 class="mb-3 text-sm font-bold uppercase tracking-wider text-primary">Data Source</h3>
            <p class="text-sm leading-relaxed">
              {{ dataSource }}
            </p>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.mono-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  letter-spacing: -0.01em;
}
</style>
