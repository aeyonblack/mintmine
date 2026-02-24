<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Copy, LogOut, ShieldAlert } from 'lucide-vue-next'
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
const deleteConfirmation = ref('')
const canDeleteAccount = computed(() => deleteConfirmation.value.trim().toUpperCase() === 'DELETE')

async function copyOrganizationId() {
  await navigator.clipboard.writeText(settingsStore.accountOrganizationId)
  showSuccessToast('Copied', 'Organization ID copied to clipboard')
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
      description="Security and account lifecycle controls for your workspace."
    />

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-secondary flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <p class="text-base font-medium text-primary">Log out of all devices</p>
          <p class="text-sm text-secondary">End all active sessions except your current one.</p>
        </div>
        <button
          class="px-3.5 py-2 rounded-lg border border-secondary text-sm text-primary hover:bg-surface-hover transition-colors inline-flex items-center gap-2"
          :disabled="isLoggingOutAll"
          @click="handleLogoutAll"
        >
          <LogOut :size="16" />
          <span>{{ isLoggingOutAll ? 'Logging out...' : 'Log out' }}</span>
        </button>
      </div>

      <div class="px-5 lg:px-6 py-4 border-b border-secondary flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <p class="text-base font-medium text-primary">Delete account</p>
          <p class="text-sm text-secondary">
            Permanently remove your MintMine account and data. Type <code>DELETE</code> to confirm.
          </p>
          <input
            v-model="deleteConfirmation"
            type="text"
            autocomplete="off"
            class="mt-3 w-full max-w-xs rounded-lg border border-secondary bg-container px-3 py-2 text-sm text-primary outline-none transition focus:border-strata-500"
            placeholder="Type DELETE"
          />
        </div>
        <button
          class="px-3.5 py-2 rounded-lg border border-error-muted text-sm text-error hover:bg-error/10 transition-colors inline-flex items-center gap-2"
          :disabled="isDeletingAccount || !canDeleteAccount"
          @click="handleDeleteAccount"
        >
          <ShieldAlert :size="16" />
          <span>{{ isDeletingAccount ? 'Deleting...' : 'Delete account' }}</span>
        </button>
      </div>

      <div class="px-5 lg:px-6 py-4 space-y-2">
        <p class="text-base font-medium text-primary">Organization ID</p>
        <div class="flex items-center justify-between gap-3 rounded-lg border border-secondary bg-container px-3 py-2.5">
          <code class="text-sm text-secondary break-all">{{ settingsStore.accountOrganizationId }}</code>
          <button
            class="p-2 rounded-md hover:bg-surface-hover text-tertiary hover:text-primary transition-colors"
            @click="copyOrganizationId"
            aria-label="Copy organization ID"
          >
            <Copy :size="16" />
          </button>
        </div>
      </div>
    </section>

    <section class="rounded-xl border border-secondary bg-surface/50 p-5 lg:p-6">
      <h3 class="text-base font-medium text-primary mb-3">Active sessions</h3>
      <div class="space-y-2">
        <div
          v-for="session in settingsStore.accountSessions"
          :key="session.id"
          class="rounded-lg border border-secondary bg-container px-3.5 py-3 flex items-center justify-between gap-3"
        >
          <div class="min-w-0">
            <p class="text-sm font-medium text-primary truncate">{{ session.label }}</p>
            <p class="text-xs text-secondary truncate">{{ session.location }} • {{ session.lastActive }}</p>
          </div>
          <span
            class="text-xs px-2 py-1 rounded-md border"
            :class="
              session.current
                ? 'border-info/30 text-info bg-info/10'
                : 'border-secondary text-tertiary bg-surface-hover'
            "
          >
            {{ session.current ? 'Current' : 'Active' }}
          </span>
        </div>
      </div>
    </section>
  </div>
</template>
