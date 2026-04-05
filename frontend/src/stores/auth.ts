import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { Session, User } from '@supabase/supabase-js'

import { supabase } from '@/services/supabase'
import { setSessionSnapshot } from '@/services/auth/session'
import {
  completeOnboarding,
  deleteAccount as deleteAccountRequest,
  type DeleteAccountResult,
  getAuthMe,
  type AppAuthUser,
  updateProfile as updateProfileRequest,
  updateOnboarding,
} from '@/services/auth'

type SignOutScope = 'global' | 'local' | 'others'

const CLIENT_STORAGE_KEYS = [
  'mintmine-last-alerts-route',
  'mintmine-sidebar-state',
  'mintmine-tracking-expanded',
  'mintmine-settings-state',
]

export const useAuthStore = defineStore('auth', () => {
  const isReady = ref(false)
  const isLoading = ref(false)
  const session = ref<Session | null>(null)
  const authUser = ref<User | null>(null)
  const appUser = ref<AppAuthUser | null>(null)
  const lastError = ref<string | null>(null)

  let initPromise: Promise<void> | null = null
  let authSubscription: { unsubscribe: () => void } | null = null
  let appUserPromise: Promise<AppAuthUser | null> | null = null

  const isAuthenticated = computed(() => Boolean(session.value?.access_token))
  const isDisabled = computed(() => appUser.value?.account_status === 'disabled')
  const billingGateRequired = computed(() => Boolean(appUser.value?.billing_gate_required))
  const needsOnboarding = computed(() => {
    if (!isAuthenticated.value || isDisabled.value) return false
    return appUser.value?.onboarding_status !== 'completed'
  })

  const displayName = computed(() => {
    if (appUser.value?.preferred_name) return appUser.value.preferred_name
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
    setSessionSnapshot(nextSession)
    if (!nextSession) {
      appUser.value = null
    }
  }

  function queueAppUserSync(force = false) {
    window.setTimeout(() => {
      void ensureAppUser(force).catch((error) => {
        const message = error instanceof Error ? error.message : String(error)
        lastError.value = message
      })
    }, 0)
  }

  function ensureAuthSubscription() {
    if (authSubscription) return

    const { data } = supabase.auth.onAuthStateChange((event, nextSession) => {
      setSessionState(nextSession)

      if (!nextSession) {
        lastError.value = null
        return
      }

      if (event === 'SIGNED_IN' || event === 'USER_UPDATED') {
        queueAppUserSync(true)
        return
      }

      if (!appUser.value) {
        queueAppUserSync(true)
      }
    })

    authSubscription = data.subscription
  }

  function clearClientState() {
    if (typeof window === 'undefined') return
    for (const key of CLIENT_STORAGE_KEYS) {
      localStorage.removeItem(key)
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

      try {
        const { data, error } = await supabase.auth.getSession()
        if (error) {
          lastError.value = error.message
        }

        setSessionState(data.session)
        ensureAuthSubscription()

        if (data.session) {
          await ensureAppUser(true)
        }

        isReady.value = true
      } finally {
        isLoading.value = false
      }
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

    if (appUserPromise) {
      return appUserPromise
    }

    appUserPromise = (async () => {
      try {
        const me = await getAuthMe()
        appUser.value = me
        lastError.value = null
        return me
      } catch (error) {
        const message = error instanceof Error ? error.message : String(error)
        lastError.value = message
        throw error
      } finally {
        appUserPromise = null
      }
    })()

    return appUserPromise
  }

  async function signInWithGoogle(nextPath: string): Promise<void> {
    const safeNext = nextPath.startsWith('/') ? nextPath : '/home/search'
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

  async function updateProfile(payload: {
    full_name?: string | null
    preferred_name?: string | null
    work_function?: string | null
    avatar_id?: string | null
    favorite_subreddits?: string[]
  }) {
    const user = await updateProfileRequest(payload)
    appUser.value = user
    return user
  }

  async function updateFavoriteSubreddits(favorite_subreddits: string[]) {
    const user = await updateProfileRequest({ favorite_subreddits })
    appUser.value = user
    return user
  }

  async function signOut(scope: SignOutScope = 'local') {
    await supabase.auth.signOut({ scope })
    setSessionState(null)
    appUser.value = null
    clearClientState()
  }

  async function deleteAccount(confirmation: string): Promise<DeleteAccountResult> {
    const result = await deleteAccountRequest(confirmation)
    try {
      await supabase.auth.signOut({ scope: 'global' })
    } catch {
      // Backend has already processed deletion; proceed with local cleanup.
    }
    setSessionState(null)
    appUser.value = null
    clearClientState()
    return result
  }

  return {
    isReady,
    isLoading,
    isAuthenticated,
    isDisabled,
    billingGateRequired,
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
    updateProfile,
    updateFavoriteSubreddits,
    signOut,
    deleteAccount,
  }
})
