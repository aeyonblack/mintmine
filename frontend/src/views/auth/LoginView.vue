<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

function sanitizeNextPath(value: unknown): string {
  if (typeof value !== 'string') return '/app/search'
  const trimmed = value.trim()
  if (!trimmed.startsWith('/')) return '/app/search'
  if (trimmed.startsWith('//')) return '/app/search'
  if (trimmed.includes('://')) return '/app/search'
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
  <main class="min-h-screen bg-base text-primary">
    <div class="mx-auto flex min-h-screen w-full max-w-5xl items-center px-6 py-16 lg:px-10">
      <section class="w-full rounded-3xl border border-secondary bg-surface p-8 shadow-border-xs md:p-12">
        <p class="text-xs font-mono uppercase tracking-[0.18em] text-muted">MintMine</p>
        <h1 class="mt-4 text-3xl font-semibold tracking-tight md:text-4xl">Continue with Google</h1>
        <p class="mt-3 max-w-2xl text-sm text-secondary md:text-base">
          Use your Google account to create your MintMine account or sign in. Email/password is disabled for MVP.
        </p>

        <div v-if="routeError" class="mt-6 rounded-xl border border-red-400/40 bg-red-500/10 px-4 py-3 text-sm text-red-200">
          {{ routeError }}
        </div>
        <div v-if="errorMessage" class="mt-6 rounded-xl border border-red-400/40 bg-red-500/10 px-4 py-3 text-sm text-red-200">
          {{ errorMessage }}
        </div>

        <button
          type="button"
          class="mt-8 inline-flex items-center justify-center rounded-xl border border-secondary bg-container px-5 py-3 text-sm font-medium text-primary transition hover:bg-surface-hover disabled:cursor-not-allowed disabled:opacity-70"
          :disabled="isSubmitting"
          @click="handleGoogleSignIn"
        >
          {{ isSubmitting ? 'Redirecting to Google...' : 'Continue with Google' }}
        </button>
      </section>
    </div>
  </main>
</template>
