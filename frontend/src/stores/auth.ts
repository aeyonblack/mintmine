import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { Session, User } from '@supabase/supabase-js'

import { supabase } from '@/services/supabase'
import {
  completeOnboarding,
  getAuthMe,
  type AppAuthUser,
  updateOnboarding,
} from '@/services/auth'

export const useAuthStore = defineStore('auth', () => {
  const isReady = ref(false)
  const isLoading = ref(false)
  const session = ref<Session | null>(null)
  const authUser = ref<User | null>(null)
  const appUser = ref<AppAuthUser | null>(null)
  const lastError = ref<string | null>(null)

  let initPromise: Promise<void> | null = null

  const isAuthenticated = computed(() => Boolean(session.value?.access_token))
  const isDisabled = computed(() => appUser.value?.account_status === 'disabled')
  const needsOnboarding = computed(() => {
    if (!isAuthenticated.value || isDisabled.value) return false
    return appUser.value?.onboarding_status !== 'completed'
  })

  const displayName = computed(() => {
    if (appUser.value?.full_name) return appUser.value.full_name
    const metadataName = authUser.value?.user_metadata?.full_name || authUser.value?.user_metadata?.name
    if (typeof metadataName === 'string' && metadataName.trim()) {
      return metadataName
    }
    const email = authUser.value?.email || ''
    return email.includes('@') ? email.split('@')[0] || 'there' : 'there'
  })

  const userEmail = computed(() => appUser.value?.email || authUser.value?.email || '')

  function setSessionState(nextSession: Session | null) {
    session.value = nextSession
    authUser.value = nextSession?.user ?? null
    if (!nextSession) {
      appUser.value = null
    }
  }

  async function initialize(): Promise<void> {
    if (initPromise) {
      return initPromise
    }

    initPromise = (async () => {
      if (isReady.value) return

      isLoading.value = true
      lastError.value = null

      const { data, error } = await supabase.auth.getSession()
      if (error) {
        lastError.value = error.message
      }

      setSessionState(data.session)

      if (data.session) {
        await ensureAppUser(true)
      }

      supabase.auth.onAuthStateChange(async (_event, nextSession) => {
        setSessionState(nextSession)
        if (nextSession) {
          await ensureAppUser(true)
        }
      })

      isReady.value = true
      isLoading.value = false
    })().finally(() => {
      initPromise = null
    })

    return initPromise
  }

  async function ensureAppUser(force = false): Promise<AppAuthUser | null> {
    if (!isAuthenticated.value) {
      appUser.value = null
      return null
    }

    if (!force && appUser.value) {
      return appUser.value
    }

    try {
      const me = await getAuthMe()
      appUser.value = me
      lastError.value = null
      return me
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error)
      lastError.value = message
      throw error
    }
  }

  async function signInWithGoogle(nextPath: string): Promise<void> {
    const safeNext = nextPath.startsWith('/') ? nextPath : '/app/search'
    const redirectTo = `${window.location.origin}/auth/callback?next=${encodeURIComponent(safeNext)}`

    const { error } = await supabase.auth.signInWithOAuth({
      provider: 'google',
      options: {
        redirectTo,
      },
    })

    if (error) {
      throw error
    }
  }

  async function handleAuthCallback(code: string | null): Promise<void> {
    if (code) {
      const { error } = await supabase.auth.exchangeCodeForSession(code)
      if (error) {
        throw error
      }
    }

    const { data, error } = await supabase.auth.getSession()
    if (error) {
      throw error
    }

    setSessionState(data.session)

    if (data.session) {
      await ensureAppUser(true)
    }
  }

  async function saveOnboardingProgress(payload: {
    onboarding_step?: number
    full_name?: string
    onboarding_data?: Record<string, unknown>
  }) {
    const user = await updateOnboarding(payload)
    appUser.value = user
    return user
  }

  async function finishOnboarding() {
    const user = await completeOnboarding()
    appUser.value = user
    return user
  }

  async function signOut() {
    await supabase.auth.signOut()
    setSessionState(null)
    appUser.value = null
  }

  return {
    isReady,
    isLoading,
    isAuthenticated,
    isDisabled,
    needsOnboarding,
    session,
    authUser,
    appUser,
    lastError,
    displayName,
    userEmail,
    initialize,
    ensureAppUser,
    signInWithGoogle,
    handleAuthCallback,
    saveOnboardingProgress,
    finishOnboarding,
    signOut,
  }
})
