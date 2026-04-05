<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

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
const router = useRouter()
const authStore = useAuthStore()

const isLoading = ref(true)
const errorMessage = ref<string | null>(null)

onMounted(async () => {
  try {
    const rawCode = route.query.code
    const code = typeof rawCode === 'string' ? rawCode : null

    await authStore.handleAuthCallback(code)

    const nextPath = sanitizeNextPath(route.query.next)
    if (authStore.needsOnboarding) {
      await router.replace({ path: '/onboarding', query: { next: nextPath } })
      return
    }

    await router.replace(nextPath)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Failed to complete sign-in'
  } finally {
    isLoading.value = false
  }
})
</script>

<template>
  <main class="min-h-screen bg-base text-primary">
    <div class="mx-auto flex min-h-screen w-full max-w-3xl items-center justify-center px-6 py-16">
      <section class="w-full rounded-2xl border border-secondary bg-surface p-8 text-center">
        <template v-if="isLoading">
          <h1 class="text-2xl font-semibold tracking-tight">Finishing sign-in...</h1>
          <p class="mt-3 text-sm text-secondary">We are validating your session and loading your workspace.</p>
        </template>
        <template v-else>
          <h1 class="text-2xl font-semibold tracking-tight">Sign-in failed</h1>
          <p class="mt-3 text-sm text-secondary">{{ errorMessage || 'Unable to complete authentication.' }}</p>
          <RouterLink
            to="/login"
            class="mt-6 inline-flex items-center justify-center rounded-xl border border-secondary px-4 py-2 text-sm text-primary hover:bg-surface-hover"
          >
            Back to login
          </RouterLink>
        </template>
      </section>
    </div>
  </main>
</template>
