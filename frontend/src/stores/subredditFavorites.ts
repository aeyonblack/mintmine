import { computed, ref, watch } from 'vue'
import { defineStore } from 'pinia'

import { useToast } from '@/composables/useToast'
import { normalizeSubredditKey } from '@/services/subreddits'
import { useAuthStore } from '@/stores/auth'

const STORAGE_PREFIX = 'mintmine-subreddit-favorites'
export const MAX_FAVORITE_SUBREDDITS = 10

function normalizeFavorites(values: readonly string[] | null | undefined) {
  if (!Array.isArray(values)) return []

  const normalized: string[] = []
  const seen = new Set<string>()

  values.forEach((value) => {
    if (normalized.length >= MAX_FAVORITE_SUBREDDITS) return

    const key = normalizeSubredditKey(value)
    if (!key || seen.has(key)) return

    seen.add(key)
    normalized.push(key)
  })

  return normalized
}

function parseFavorites(raw: string | null) {
  if (!raw) return []

  try {
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? normalizeFavorites(parsed.filter((value) => typeof value === 'string')) : []
  } catch {
    return []
  }
}

export const useSubredditFavoritesStore = defineStore('subredditFavorites', () => {
  const authStore = useAuthStore()
  const { error: showErrorToast } = useToast()

  const favorites = ref<string[]>([])
  const loadedStorageKey = ref<string | null>(null)
  const lastSyncedFavorites = ref<string[]>([])

  const storageKey = computed(() => {
    const userKey =
      authStore.appUser?.id || authStore.authUser?.id || authStore.userEmail || 'anonymous'
    return `${STORAGE_PREFIX}:${userKey}`
  })

  const serverFavorites = computed(() =>
    normalizeFavorites(authStore.appUser?.favorite_subreddits),
  )

  const serverFavoritesSignature = computed(() => JSON.stringify(serverFavorites.value))

  let pendingPersistFavorites: string[] | null = null
  let persistPromise: Promise<void> | null = null
  let isPersisting = false

  function readStorage(nextKey = storageKey.value) {
    if (typeof window === 'undefined') return []

    loadedStorageKey.value = nextKey
    return parseFavorites(localStorage.getItem(nextKey))
  }

  function persistLocal(nextFavorites = favorites.value) {
    if (typeof window === 'undefined') return

    const key = loadedStorageKey.value || storageKey.value
    loadedStorageKey.value = key
    localStorage.setItem(key, JSON.stringify(normalizeFavorites(nextFavorites)))
  }

  function setLocalFavorites(nextFavorites: string[]) {
    favorites.value = normalizeFavorites(nextFavorites)
    persistLocal(favorites.value)
  }

  function syncFromSource() {
    if (!authStore.appUser) {
      const localFavorites = readStorage(storageKey.value)
      favorites.value = localFavorites
      lastSyncedFavorites.value = localFavorites
      return
    }

    const dbFavorites = serverFavorites.value
    const localFavorites = readStorage(storageKey.value)

    if (dbFavorites.length === 0 && localFavorites.length > 0) {
      favorites.value = localFavorites
      pendingPersistFavorites = localFavorites
      void flushPersistQueue()
      return
    }

    favorites.value = dbFavorites
    lastSyncedFavorites.value = dbFavorites
    persistLocal(dbFavorites)
  }

  async function flushPersistQueue() {
    if (persistPromise) return persistPromise

    persistPromise = (async () => {
      while (pendingPersistFavorites) {
        const nextFavorites = pendingPersistFavorites
        pendingPersistFavorites = null

        if (!authStore.appUser) {
          lastSyncedFavorites.value = nextFavorites
          continue
        }

        try {
          isPersisting = true
          const user = await authStore.updateFavoriteSubreddits(nextFavorites)
          const syncedFavorites = normalizeFavorites(user.favorite_subreddits)
          favorites.value = syncedFavorites
          lastSyncedFavorites.value = syncedFavorites
          persistLocal(syncedFavorites)
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Unable to save favorites right now.'
          showErrorToast('Favorites not saved', message)
          if (pendingPersistFavorites === null) {
            pendingPersistFavorites = normalizeFavorites(favorites.value)
          }
          break
        } finally {
          isPersisting = false
        }
      }
    })().finally(() => {
      persistPromise = null
    })

    return persistPromise
  }

  function schedulePersist(nextFavorites: string[]) {
    const normalized = normalizeFavorites(nextFavorites)
    setLocalFavorites(normalized)

    if (!authStore.appUser) {
      lastSyncedFavorites.value = normalized
      return
    }

    pendingPersistFavorites = normalized
    void flushPersistQueue()
  }

  function hydrate() {
    syncFromSource()
  }

  function setFavorites(nextFavorites: string[]) {
    schedulePersist(nextFavorites)
  }

  function canAddFavorite(subreddit: string) {
    const key = normalizeSubredditKey(subreddit)
    if (!key) return false
    if (favorites.value.includes(key)) return true
    return favorites.value.length < MAX_FAVORITE_SUBREDDITS
  }

  function addFavorite(subreddit: string) {
    const key = normalizeSubredditKey(subreddit)
    if (!key || favorites.value.includes(key) || favorites.value.length >= MAX_FAVORITE_SUBREDDITS) {
      return false
    }

    schedulePersist([...favorites.value, key])
    return true
  }

  function removeFavorite(subreddit: string) {
    const key = normalizeSubredditKey(subreddit)
    if (!key || !favorites.value.includes(key)) return false

    schedulePersist(favorites.value.filter((favorite) => favorite !== key))
    return true
  }

  function toggleFavorite(subreddit: string) {
    const key = normalizeSubredditKey(subreddit)
    if (!key) return false

    if (favorites.value.includes(key)) {
      return removeFavorite(key)
    }

    return addFavorite(key)
  }

  function isFavorite(subreddit: string) {
    return favorites.value.includes(normalizeSubredditKey(subreddit))
  }

  watch(storageKey, () => {
    syncFromSource()
  }, { immediate: true })

  watch(() => authStore.appUser?.id ?? null, () => {
    syncFromSource()
  })

  watch(serverFavoritesSignature, () => {
    if (isPersisting) return
    syncFromSource()
  })

  return {
    favorites,
    hydrate,
    setFavorites,
    canAddFavorite,
    addFavorite,
    removeFavorite,
    toggleFavorite,
    isFavorite,
    lastSyncedFavorites,
  }
})
