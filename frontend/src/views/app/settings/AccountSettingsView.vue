<script setup lang="ts">
import { Copy, LogOut, ShieldAlert } from 'lucide-vue-next'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const { info: showInfoToast, success: showSuccessToast } = useToast()

async function copyOrganizationId() {
  await navigator.clipboard.writeText(settingsStore.accountOrganizationId)
  showSuccessToast('Copied', 'Organization ID copied to clipboard')
}

function handleLogoutAll() {
  showInfoToast('Coming soon', 'Auth session management will be wired in a follow-up pass')
}

function handleDeleteAccount() {
  showInfoToast('Coming soon', 'Account deletion will be enabled after auth flow is finalized')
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
          @click="handleLogoutAll"
        >
          <LogOut :size="16" />
          <span>Log out</span>
        </button>
      </div>

      <div class="px-5 lg:px-6 py-4 border-b border-secondary flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <p class="text-base font-medium text-primary">Delete account</p>
          <p class="text-sm text-secondary">Permanently remove your MintMine account and data.</p>
        </div>
        <button
          class="px-3.5 py-2 rounded-lg border border-error-muted text-sm text-error hover:bg-error/10 transition-colors inline-flex items-center gap-2"
          @click="handleDeleteAccount"
        >
          <ShieldAlert :size="16" />
          <span>Delete account</span>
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
