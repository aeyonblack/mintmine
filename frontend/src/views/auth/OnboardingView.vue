<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'

interface OnboardingDraft {
  full_name: string
  primary_goal: string
  channels: string[]
}

const TOTAL_STEPS = 3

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

const step = ref(1)
const isSaving = ref(false)
const errorMessage = ref<string | null>(null)

const draft = ref<OnboardingDraft>({
  full_name: '',
  primary_goal: '',
  channels: ['email'],
})

const accountEmail = computed(() => authStore.userEmail || 'your account email')

const stepTitle = computed(() => {
  if (step.value === 1) return 'Set up your profile'
  if (step.value === 2) return 'Tell us your goal'
  return 'Confirm alert delivery'
})

const progressWidth = computed(() => `${Math.round((step.value / TOTAL_STEPS) * 100)}%`)

const nextPath = computed(() => sanitizeNextPath(route.query.next))

async function persistStep(currentStep: number) {
  await authStore.saveOnboardingProgress({
    onboarding_step: currentStep,
    full_name: draft.value.full_name,
    onboarding_data: {
      primary_goal: draft.value.primary_goal,
      channels: draft.value.channels,
    },
  })
}

async function handleContinue() {
  if (step.value === 1 && !draft.value.full_name.trim()) {
    errorMessage.value = 'Please enter your name to continue.'
    return
  }

  errorMessage.value = null
  isSaving.value = true

  try {
    if (step.value < TOTAL_STEPS) {
      await persistStep(step.value + 1)
      step.value += 1
      return
    }

    await authStore.finishOnboarding()
    await router.replace(nextPath.value)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Unable to save onboarding progress'
  } finally {
    isSaving.value = false
  }
}

async function handleBack() {
  if (step.value <= 1) return

  step.value -= 1
  errorMessage.value = null
  try {
    await persistStep(step.value)
  } catch {
    // Best-effort state sync; local UI state is still source of truth while user is onboarding.
  }
}

onMounted(async () => {
  if (!authStore.isReady) {
    await authStore.initialize()
  }

  if (!authStore.appUser) {
    await authStore.ensureAppUser()
  }

  const appUser = authStore.appUser
  if (!appUser) return

  const onboardingData = appUser.onboarding_data || {}

  draft.value.full_name = appUser.full_name || authStore.displayName || ''
  draft.value.primary_goal =
    typeof onboardingData.primary_goal === 'string' ? onboardingData.primary_goal : ''
  draft.value.channels = ['email']

  step.value = Math.min(Math.max(appUser.onboarding_step || 1, 1), TOTAL_STEPS)
})
</script>

<template>
  <main class="min-h-screen bg-base text-primary">
    <div class="mx-auto flex min-h-screen w-full max-w-4xl items-center px-6 py-16 lg:px-10">
      <section class="w-full rounded-3xl border border-secondary bg-surface p-8 md:p-12">
        <p class="text-xs font-mono uppercase tracking-[0.18em] text-muted">Onboarding</p>
        <h1 class="mt-3 text-3xl font-semibold tracking-tight">{{ stepTitle }}</h1>

        <div class="mt-6 h-2 w-full rounded-full bg-container">
          <div class="h-2 rounded-full bg-info-400 transition-all" :style="{ width: progressWidth }" />
        </div>

        <div v-if="step === 1" class="mt-8 space-y-3">
          <label class="text-sm font-medium text-secondary" for="full-name">Your name</label>
          <input
            id="full-name"
            v-model="draft.full_name"
            type="text"
            class="w-full rounded-xl border border-secondary bg-container px-4 py-3 text-sm outline-none transition focus:border-strata-500"
            placeholder="Jane Founder"
          />
        </div>

        <div v-else-if="step === 2" class="mt-8 space-y-3">
          <label class="text-sm font-medium text-secondary" for="goal">What are you trying to find with MintMine?</label>
          <textarea
            id="goal"
            v-model="draft.primary_goal"
            rows="4"
            class="w-full rounded-xl border border-secondary bg-container px-4 py-3 text-sm outline-none transition focus:border-strata-500"
            placeholder="Examples: find churn signals, monitor competitor complaints, spot feature requests"
          />
        </div>

        <div v-else class="mt-8 space-y-4">
          <div class="rounded-2xl border border-secondary bg-container px-5 py-5">
            <p class="text-sm font-medium text-primary">Email delivery is live at launch</p>
            <p class="mt-1 text-sm leading-6 text-secondary">
              MintMine will send alerts to
              <span class="font-medium text-primary">{{ accountEmail }}</span>.
            </p>
          </div>

          <div class="rounded-2xl border border-secondary bg-surface px-5 py-5">
            <p class="text-sm font-medium text-primary">More connectors are coming soon</p>
            <p class="mt-1 text-sm leading-6 text-secondary">
              Slack, Discord, and Telegram will appear in settings after launch. Nothing extra is
              needed for email delivery.
            </p>
          </div>
        </div>

        <div v-if="errorMessage" class="mt-6 rounded-xl border border-red-400/40 bg-red-500/10 px-4 py-3 text-sm text-red-200">
          {{ errorMessage }}
        </div>

        <div class="mt-8 flex items-center justify-between gap-3">
          <button
            type="button"
            class="rounded-xl border border-secondary px-4 py-2 text-sm text-secondary transition hover:bg-surface-hover disabled:opacity-50"
            :disabled="step === 1 || isSaving"
            @click="handleBack"
          >
            Back
          </button>

          <button
            type="button"
            class="rounded-xl bg-[var(--action-primary-bg)] px-5 py-2.5 text-sm font-medium text-[var(--action-primary-text)] transition hover:bg-[var(--action-primary-bg-hover)] disabled:cursor-not-allowed disabled:opacity-70"
            :disabled="isSaving"
            @click="handleContinue"
          >
            {{ isSaving ? 'Saving...' : step < TOTAL_STEPS ? 'Continue' : 'Finish setup' }}
          </button>
        </div>
      </section>
    </div>
  </main>
</template>
