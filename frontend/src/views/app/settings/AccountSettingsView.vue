<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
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
    const message = error instanceof Error ? error.message : 'Unable to log out from all devices'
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
    const message = error instanceof Error ? error.message : 'Unable to delete account'
    showErrorToast('Delete failed', message)
  } finally {
    isDeletingAccount.value = false
  }
}
</script>

<template>
  <div class="space-y-6">
    <SettingsSectionHeader
      title="Account"
      description="Manage sessions and account lifecycle controls."
    />

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-secondary flex items-center justify-between gap-4">
        <div>
          <h3 class="text-base font-medium text-primary">Session access</h3>
          <p class="text-sm text-secondary mt-0.5">Control active logins and sign-out behavior.</p>
        </div>
        <button
          class="shrink-0 px-4 py-2 rounded-lg bg-white text-black text-sm font-semibold transition-colors hover:bg-gray-100 disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:bg-white"
          :disabled="isLoggingOutAll"
          @click="handleLogoutAll"
        >
          {{ isLoggingOutAll ? 'Logging out...' : 'Log out all devices' }}
        </button>
      </div>

      <div class="p-5 lg:p-6">
        <div class="rounded-lg border border-secondary bg-container px-3.5 py-2.5 mb-3">
          <p class="text-[11px] uppercase tracking-wide text-tertiary">Signed-in email</p>
          <p class="text-sm text-secondary truncate mt-1">{{ signedInEmail }}</p>
        </div>

        <div class="flex items-center justify-between gap-3">
          <p class="text-sm font-medium text-primary">Active sessions</p>
          <span class="text-xs text-secondary">{{ activeSessionCount }}</span>
        </div>

        <div class="mt-3 space-y-2">
          <div
            v-if="settingsStore.accountSessionsLoading"
            class="rounded-lg border border-secondary bg-container px-3.5 py-2.5 text-sm text-secondary"
          >
            Loading active sessions...
          </div>

          <div
            v-else-if="settingsStore.accountSessionsError"
            class="rounded-lg border border-secondary bg-container px-3.5 py-2.5 text-sm text-secondary"
          >
            {{ settingsStore.accountSessionsError }}
          </div>

          <div
            v-else-if="settingsStore.accountSessions.length === 0"
            class="rounded-lg border border-secondary bg-container px-3.5 py-2.5 text-sm text-secondary"
          >
            No active sessions found.
          </div>

          <div
            v-for="session in settingsStore.accountSessions"
            :key="session.id"
            class="rounded-lg border border-secondary bg-container px-3.5 py-2.5 flex items-center justify-between gap-3"
          >
            <div class="min-w-0">
              <p class="text-sm text-primary truncate">{{ session.label }}</p>
              <p class="text-xs text-secondary truncate">{{ session.location }} • {{ session.lastActive }}</p>
            </div>
            <span class="text-xs text-secondary">{{ session.current ? 'Current' : 'Active' }}</span>
          </div>
        </div>
      </div>
    </section>

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-secondary">
        <h3 class="text-base font-medium text-primary">Delete account</h3>
        <p class="text-sm text-secondary mt-0.5">
          This permanently removes your MintMine account and data.
        </p>
      </div>

      <div class="p-5 lg:p-6 flex items-center justify-end">
        <button
          class="px-4 py-2 rounded-lg bg-error text-white text-sm font-semibold transition-colors hover:bg-error/90"
          @click="openDeleteModal"
        >
          Delete account
        </button>
      </div>
    </section>

    <Teleport to="body">
      <div
        v-if="isDeleteModalOpen"
        class="fixed inset-0 z-[100] flex items-center justify-center p-4"
      >
        <div class="absolute inset-0 bg-black/60" @click="closeDeleteModal" />

        <div class="relative w-full max-w-md rounded-xl border border-secondary bg-surface overflow-hidden">
          <div class="px-5 py-4 border-b border-secondary">
            <h3 class="text-base font-medium text-primary">Delete account</h3>
            <p class="text-sm text-secondary mt-1">
              Type <code>DELETE</code> to confirm permanent deletion.
            </p>
          </div>

          <div class="px-5 py-4 space-y-4">
            <input
              v-model="deleteConfirmation"
              type="text"
              autocomplete="off"
              class="w-full h-11 rounded-lg border border-secondary bg-container px-3.5 text-sm text-primary placeholder:text-tertiary focus:outline-none focus:border-info/40"
              placeholder="DELETE"
            />

            <div class="flex justify-end gap-2">
              <button
                class="px-4 py-2 rounded-lg border border-secondary text-sm font-medium text-primary hover:bg-surface-hover transition-colors"
                :disabled="isDeletingAccount"
                @click="closeDeleteModal"
              >
                Cancel
              </button>
              <button
                class="px-4 py-2 rounded-lg bg-error text-white text-sm font-semibold transition-colors hover:bg-error/90 disabled:cursor-not-allowed disabled:opacity-50"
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
