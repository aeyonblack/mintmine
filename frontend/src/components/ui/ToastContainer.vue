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
            'pointer-events-auto w-96 max-w-[calc(100vw-2rem)] overflow-hidden rounded-xl border bg-surface shadow-2xl backdrop-blur-sm mono-font',
            toast.type === 'success' && 'border-success/35',
            toast.type === 'error' && 'border-error/35',
            toast.type === 'info' && 'border-secondary',
          ]"
        >
          <div class="flex items-start gap-3 p-4">
            <!-- Icon -->
            <div
              :class="[
                'flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-lg',
                toast.type === 'success' && 'bg-success/12',
                toast.type === 'error' && 'bg-error/12',
                toast.type === 'info' && 'bg-surface-inset',
              ]"
            >
              <CheckCircle2 v-if="toast.type === 'success'" :size="20" class="text-success" />
              <XCircle v-else-if="toast.type === 'error'" :size="20" class="text-error" />
              <Info v-else :size="20" class="text-secondary" />
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h4
                :class="[
                  'text-sm font-semibold mb-1',
                  toast.type === 'success' && 'text-primary',
                  toast.type === 'error' && 'text-primary',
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
              class="flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-md text-secondary transition-colors hover:bg-surface-hover hover:text-primary"
            >
              <X :size="14" />
            </button>
          </div>

          <!-- Progress bar -->
          <div
            :class="[
              'h-1 w-full animate-progress',
              toast.type === 'success' && 'bg-success',
              toast.type === 'error' && 'bg-error',
              toast.type === 'info' && 'bg-info',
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
