<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

function sanitizeNextPath(value: unknown): string {
  if (typeof value !== 'string') return '/home/search'
  const trimmed = value.trim()
  if (!trimmed.startsWith('/')) return '/home/search'
  if (trimmed.startsWith('//')) return '/home/search'
  if (trimmed.includes('://')) return '/home/search'
  return trimmed
}

const route = useRoute()
const authStore = useAuthStore()
const isSubmitting = ref(false)
const errorMessage = ref<string | null>(null)

const nextPath = computed(() => sanitizeNextPath(route.query.next))

const routeError = computed(() => {
  const error = String(route.query.error || '')
  if (error === 'access_denied') {
    return 'Your account is currently disabled. Contact support for access.'
  }
  return ''
})

async function handleGoogleSignIn() {
  isSubmitting.value = true
  errorMessage.value = null
  try {
    await authStore.signInWithGoogle(nextPath.value)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Unable to start Google sign-in'
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <main
    class="relative min-h-screen overflow-hidden bg-[var(--color-strata-950)] text-[var(--text-primary)] flex items-center justify-center p-6 font-sans"
  >
    <!-- Subtle Honeycomb Background Pattern -->
    <div class="absolute inset-0 z-0 opacity-40 pointer-events-none">
      <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <pattern id="login-honeycomb" width="56" height="48.5" patternUnits="userSpaceOnUse">
            <!-- First hexagon -->
            <path
              d="M28 1 L41 9 L41 24 L28 32 L15 24 L15 9 Z"
              fill="none"
              stroke="var(--color-strata-800)"
              stroke-width="1"
            />
            <!-- Second hexagon (offset) -->
            <path
              d="M0 25 L13 33 L13 48 L0 56 L-13 48 L-13 33 Z"
              fill="none"
              stroke="var(--color-strata-800)"
              stroke-width="1"
            />
            <!-- Third hexagon (offset, right side) -->
            <path
              d="M56 25 L69 33 L69 48 L56 56 L43 48 L43 33 Z"
              fill="none"
              stroke="var(--color-strata-800)"
              stroke-width="1"
            />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#login-honeycomb)" />
      </svg>
    </div>

    <div
      class="relative z-10 w-full max-w-sm rounded-3xl border border-secondary bg-surface p-6 shadow-2xl"
    >
      <!-- Branding / Header -->
      <div class="mb-12 flex flex-col items-center text-center">
        <img src="@/assets/logo_mintmine.svg" alt="MintMine Logo" class="mb-6 h-8 w-auto" />
        <h1 class="text-2xl font-medium tracking-tight mb-2">Sign in to MintMine</h1>
        <p class="text-sm text-[var(--text-secondary)]">Welcome back.</p>
      </div>

      <!-- Error States -->
      <div
        v-if="routeError"
        class="mb-6 rounded-lg bg-[var(--color-pain)]/10 px-4 py-3 text-sm text-[var(--color-pain)] border border-[var(--color-pain)]/20 text-center font-medium"
      >
        {{ routeError }}
      </div>
      <div
        v-if="errorMessage"
        class="mb-6 rounded-lg bg-[var(--color-pain)]/10 px-4 py-3 text-sm text-[var(--color-pain)] border border-[var(--color-pain)]/20 text-center font-medium"
      >
        {{ errorMessage }}
      </div>

      <!-- Actions -->
      <div class="flex flex-col">
        <button
          type="button"
          class="group flex w-full items-center justify-center gap-3 rounded-lg bg-[var(--action-primary-bg)] px-4 py-3.5 text-sm font-semibold text-[var(--action-primary-text)] transition-all hover:scale-[1.02] hover:bg-[var(--action-primary-bg-hover)] active:scale-[0.98] disabled:pointer-events-none disabled:opacity-50"
          :disabled="isSubmitting"
          @click="handleGoogleSignIn"
        >
          <img src="@/assets/google-svgrepo-com.svg" alt="Google" class="h-5 w-5" />
          <span>{{ isSubmitting ? 'Authenticating...' : 'Continue with Google' }}</span>
        </button>
      </div>

      <!-- Footer -->
      <div class="mt-10 text-center text-xs text-[var(--text-muted)]">
        By continuing, you agree to our <br />
        <a
          href="#"
          class="transition-colors hover:text-[var(--text-primary)] hover:underline underline-offset-4"
          >Terms of Service</a
        >
        and
        <a
          href="#"
          class="transition-colors hover:text-[var(--text-primary)] hover:underline underline-offset-4"
          >Privacy Policy</a
        >
      </div>
    </div>
  </main>
</template>

<style scoped>
@keyframes shimmer {
  100% {
    transform: translateX(100%);
  }
}
</style>
