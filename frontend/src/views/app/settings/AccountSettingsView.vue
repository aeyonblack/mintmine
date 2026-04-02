<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { LogOut, Shield, Trash2 } from 'lucide-vue-next'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useAuthStore } from '@/stores/auth'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const authStore = useAuthStore()
const router = useRouter()
const { error: showErrorToast, success: showSuccessToast } = useToast()

const isLoggingOutAll = ref(false)
const isDeletingAccount = ref(false)
const isDeleteModalOpen = ref(false)
const deleteConfirmation = ref('')

const canDeleteAccount = computed(() => deleteConfirmation.value.trim().toUpperCase() === 'DELETE')
const activeSessionCount = computed(() => settingsStore.accountSessions.length)
const signedInEmail = computed(() => authStore.userEmail || 'Not available')

const summaryCopy = computed(() => {
  return 'Review active sessions, sign-out behavior, and irreversible account controls.'
})

const detailLine = computed(() => {
  return `${signedInEmail.value} • ${activeSessionCount.value} active session${activeSessionCount.value === 1 ? '' : 's'}.`
})

onMounted(() => {
  void settingsStore.refreshAccountSessions()
})

function openDeleteModal() {
  deleteConfirmation.value = ''
  isDeleteModalOpen.value = true
}

function closeDeleteModal() {
  if (isDeletingAccount.value) return
  isDeleteModalOpen.value = false
  deleteConfirmation.value = ''
}

async function handleLogoutAll() {
  if (isLoggingOutAll.value) return
  isLoggingOutAll.value = true
  try {
    await authStore.signOut('global')
    await router.replace('/login')
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Unable to log out from all devices.'
    showErrorToast('Logout failed', message)
  } finally {
    isLoggingOutAll.value = false
  }
}

async function handleDeleteAccount() {
  if (isDeletingAccount.value) return
  if (!canDeleteAccount.value) {
    showErrorToast('Confirmation required', 'Type DELETE to confirm account deletion.')
    return
  }

  isDeletingAccount.value = true
  try {
    const result = await authStore.deleteAccount(deleteConfirmation.value)
    if (result.auth_user_deleted) {
      showSuccessToast('Account deleted', 'Your account and associated data were removed.')
    } else {
      showSuccessToast(
        'Account disabled',
        'Your local data was removed and account access was disabled.',
      )
    }
    closeDeleteModal()
    await router.replace('/')
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Unable to delete account.'
    showErrorToast('Delete failed', message)
  } finally {
    isDeletingAccount.value = false
  }
}
</script>

<template>
  <div class="space-y-10 text-primary">
    <section class="space-y-8 border-b border-strata-900 pb-10">
      <div class="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
        <div class="flex gap-5">
          <div class="flex h-14 w-14 shrink-0 items-start justify-center pt-1 text-primary">
            <Shield :size="40" :stroke-width="1.6" />
          </div>

          <div class="space-y-3">
            <div class="space-y-1.5">
              <h1 class="text-3xl font-semibold tracking-tight text-primary sm:text-4xl">
                Account
              </h1>
              <p class="text-lg leading-8 text-secondary">
                {{ summaryCopy }}
              </p>
            </div>

            <p class="text-sm leading-6 text-tertiary">
              {{ detailLine }}
            </p>
          </div>
        </div>

        <button
          type="button"
          class="inline-flex items-center gap-2 rounded-2xl bg-[var(--action-primary-bg)] px-5 py-3 text-sm font-semibold text-[var(--action-primary-text)] transition-colors hover:bg-[var(--action-primary-bg-hover)] disabled:cursor-not-allowed disabled:opacity-50"
          :disabled="isLoggingOutAll"
          @click="handleLogoutAll"
        >
          <LogOut :size="15" />
          <span>{{ isLoggingOutAll ? 'Logging out...' : 'Log out all devices' }}</span>
        </button>
      </div>
    </section>

    <section class="space-y-6">
      <SettingsSectionHeader
        title="Session access"
        description="Signed-in email and currently active MintMine sessions."
      />

      <div class="space-y-4">
        <div class="flex flex-wrap items-center gap-x-6 gap-y-2 text-sm">
          <p class="text-secondary">
            <span class="text-tertiary">Signed in as</span>
            <span class="ml-2 text-primary">{{ signedInEmail }}</span>
          </p>
          <p class="text-secondary">
            <span class="text-tertiary">Active sessions</span>
            <span class="ml-2 text-primary">{{ activeSessionCount }}</span>
          </p>
        </div>

        <div v-if="settingsStore.accountSessionsLoading" class="space-y-4">
          <div class="hidden rounded-3xl border border-strata-800 bg-surface md:block">
            <div class="grid grid-cols-[1.2fr_1.2fr_0.7fr] gap-4 px-6 py-4">
              <div v-for="index in 3" :key="index" class="h-5 rounded shimmer" />
            </div>
            <div
              v-for="row in 3"
              :key="row"
              class="grid grid-cols-[1.2fr_1.2fr_0.7fr] gap-4 border-t border-strata-800 px-6 py-5"
            >
              <div v-for="index in 3" :key="index" class="h-6 rounded shimmer" />
            </div>
          </div>

          <div class="space-y-3 md:hidden">
            <div
              v-for="row in 3"
              :key="row"
              class="rounded-3xl border border-strata-800 bg-surface p-5"
            >
              <div class="space-y-3">
                <div class="h-6 w-40 rounded shimmer" />
                <div class="h-5 w-32 rounded shimmer" />
              </div>
            </div>
          </div>
        </div>

        <div
          v-else-if="settingsStore.accountSessionsError"
          class="space-y-2 border-t border-strata-900 pt-6"
        >
          <p class="text-base font-medium text-primary">Unable to load sessions</p>
          <p class="text-sm leading-6 text-secondary">
            {{ settingsStore.accountSessionsError }}
          </p>
        </div>

        <div
          v-else-if="settingsStore.accountSessions.length === 0"
          class="space-y-2 border-t border-strata-900 pt-6"
        >
          <p class="text-base font-medium text-primary">No active sessions found</p>
          <p class="text-sm leading-6 text-secondary">
            Session activity will appear here after the next authenticated visit.
          </p>
        </div>

        <div v-else class="space-y-4">
          <div class="hidden rounded-3xl border border-strata-800 bg-surface md:block">
            <div
              class="grid grid-cols-[1.2fr_1.2fr_0.7fr] gap-4 px-6 py-4 text-sm font-medium text-tertiary"
            >
              <p>Session</p>
              <p>Location and activity</p>
              <p>Status</p>
            </div>

            <article
              v-for="session in settingsStore.accountSessions"
              :key="session.id"
              class="grid grid-cols-[1.2fr_1.2fr_0.7fr] gap-4 border-t border-strata-800 px-6 py-5"
            >
              <p class="text-base font-medium text-primary">{{ session.label }}</p>
              <p class="text-base text-secondary">{{ session.location }} • {{ session.lastActive }}</p>
              <div class="flex items-start">
                <span
                  class="rounded-full px-3 py-1.5 text-sm font-medium"
                  :class="
                    session.current
                      ? 'border border-info-muted bg-info-900/20 text-info-100'
                      : 'border border-strata-700 bg-surface-inset text-secondary'
                  "
                >
                  {{ session.current ? 'Current' : 'Active' }}
                </span>
              </div>
            </article>
          </div>

          <div class="space-y-3 md:hidden">
            <article
              v-for="session in settingsStore.accountSessions"
              :key="session.id"
              class="space-y-4 rounded-3xl border border-strata-800 bg-surface p-5"
            >
              <div class="flex items-start justify-between gap-4">
                <div class="space-y-1">
                  <p class="text-base font-medium text-primary">{{ session.label }}</p>
                  <p class="text-sm text-secondary">{{ session.location }} • {{ session.lastActive }}</p>
                </div>
                <span
                  class="rounded-full px-3 py-1.5 text-xs font-medium"
                  :class="
                    session.current
                      ? 'border border-info-muted bg-info-900/20 text-info-100'
                      : 'border border-strata-700 bg-surface-inset text-secondary'
                  "
                >
                  {{ session.current ? 'Current' : 'Active' }}
                </span>
              </div>
            </article>
          </div>
        </div>
      </div>
    </section>

    <section class="space-y-6 border-t border-strata-900 pt-10">
      <SettingsSectionHeader
        title="Delete account"
        description="This permanently removes your MintMine account and associated data."
      />

      <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <p class="max-w-2xl text-sm leading-6 text-secondary">
          This action cannot be reversed. You will lose workspace access, saved profile data, and local account history.
        </p>

        <button
          type="button"
          class="inline-flex items-center gap-2 rounded-2xl bg-error px-5 py-3 text-sm font-semibold text-white transition-colors hover:bg-error/90"
          @click="openDeleteModal"
        >
          <Trash2 :size="15" />
          <span>Delete account</span>
        </button>
      </div>
    </section>

    <Teleport to="body">
      <div
        v-if="isDeleteModalOpen"
        class="fixed inset-0 z-[100] flex items-center justify-center p-4"
      >
        <div class="absolute inset-0 bg-black/60" @click="closeDeleteModal" />

        <div class="relative w-full max-w-md overflow-hidden rounded-[28px] border border-strata-800 bg-surface">
          <div class="border-b border-strata-800 px-5 py-4">
            <h3 class="text-base font-medium text-primary">Delete account</h3>
            <p class="mt-1 text-sm text-secondary">
              Type <code>DELETE</code> to confirm permanent deletion.
            </p>
          </div>

          <div class="space-y-4 px-5 py-4">
            <input
              v-model="deleteConfirmation"
              type="text"
              autocomplete="off"
              class="h-11 w-full rounded-xl border border-strata-800 bg-surface-inset px-3.5 text-sm text-primary placeholder:text-tertiary focus:outline-none focus:border-info/40"
              placeholder="DELETE"
            />

            <div class="flex justify-end gap-2">
              <button
                type="button"
                class="rounded-2xl border border-strata-700 bg-surface-inset px-4 py-2.5 text-sm font-medium text-primary transition-colors hover:border-strata-650 hover:bg-surface-hover disabled:cursor-not-allowed disabled:opacity-50"
                :disabled="isDeletingAccount"
                @click="closeDeleteModal"
              >
                Cancel
              </button>
              <button
                type="button"
                class="rounded-2xl bg-error px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-error/90 disabled:cursor-not-allowed disabled:opacity-50"
                :disabled="isDeletingAccount || !canDeleteAccount"
                @click="handleDeleteAccount"
              >
                {{ isDeletingAccount ? 'Deleting...' : 'Delete' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>
