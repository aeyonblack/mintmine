<script setup lang="ts">
/**
 * ToastContainer - Global toast notification display
 *
 * Shows success, error, and info toasts with animations
 */
import { useToast } from '@/composables/useToast'
import { CheckCircle2, XCircle, Info, X } from 'lucide-vue-next'

const { toasts, dismiss } = useToast()
</script>

<template>
  <Teleport to="body">
    <div class="fixed top-4 right-4 z-[100] space-y-3 pointer-events-none">
      <TransitionGroup
        enter-active-class="transition-all duration-300 ease-out"
        leave-active-class="transition-all duration-200 ease-in"
        enter-from-class="opacity-0 translate-x-8 scale-95"
        leave-to-class="opacity-0 translate-x-8 scale-95"
      >
        <div
          v-for="toast in toasts"
          :key="toast.id"
          :class="[
            'pointer-events-auto w-96 max-w-[calc(100vw-2rem)] rounded-xl shadow-2xl border backdrop-blur-sm overflow-hidden mono-font',
            toast.type === 'success' && 'bg-sky-900/90 border-sky-500/50',
            toast.type === 'error' && 'bg-red-900/90 border-red-500/50',
            toast.type === 'info' && 'bg-strata-800/90 border-strata-600',
          ]"
        >
          <div class="flex items-start gap-3 p-4">
            <!-- Icon -->
            <div
              :class="[
                'flex-shrink-0 w-10 h-10 rounded-lg flex items-center justify-center',
                toast.type === 'success' && 'bg-sky-500/20',
                toast.type === 'error' && 'bg-red-500/20',
                toast.type === 'info' && 'bg-strata-700',
              ]"
            >
              <CheckCircle2
                v-if="toast.type === 'success'"
                :size="20"
                class="text-sky-400"
              />
              <XCircle
                v-else-if="toast.type === 'error'"
                :size="20"
                class="text-red-400"
              />
              <Info v-else :size="20" class="text-secondary" />
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h4
                :class="[
                  'text-sm font-semibold mb-1',
                  toast.type === 'success' && 'text-sky-300',
                  toast.type === 'error' && 'text-red-300',
                  toast.type === 'info' && 'text-primary',
                ]"
              >
                {{ toast.title }}
              </h4>
              <p v-if="toast.message" class="text-xs text-secondary leading-relaxed">
                {{ toast.message }}
              </p>
            </div>

            <!-- Close button -->
            <button
              @click="dismiss(toast.id)"
              class="flex-shrink-0 w-6 h-6 rounded-md hover:bg-white/10 flex items-center justify-center text-secondary hover:text-primary transition-colors"
            >
              <X :size="14" />
            </button>
          </div>

          <!-- Progress bar -->
          <div
            :class="[
              'h-1 w-full animate-progress',
              toast.type === 'success' && 'bg-sky-500',
              toast.type === 'error' && 'bg-red-500',
              toast.type === 'info' && 'bg-strata-600',
            ]"
          />
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<style scoped>
.mono-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  letter-spacing: -0.01em;
}

@keyframes progress {
  from {
    transform: scaleX(1);
  }
  to {
    transform: scaleX(0);
  }
}

.animate-progress {
  animation: progress 5s linear forwards;
  transform-origin: left;
}
</style>
