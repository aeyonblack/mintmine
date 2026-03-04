<script setup lang="ts">
import { computed, reactive, watch } from 'vue'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import SettingsToggle from '@/components/settings/SettingsToggle.vue'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const { info: showInfoToast, success: showSuccessToast } = useToast()

const form = reactive({
  sharedChats: 'private' as 'private' | 'team',
  locationMetadataEnabled: true,
  improveModelEnabled: true,
})

watch(
  () => settingsStore.privacy,
  (privacy) => {
    form.sharedChats = privacy.sharedChats
    form.locationMetadataEnabled = privacy.locationMetadataEnabled
    form.improveModelEnabled = privacy.improveModelEnabled
  },
  { immediate: true, deep: true },
)

const hasUnsavedChanges = computed(() => {
  return (
    form.sharedChats !== settingsStore.privacy.sharedChats ||
    form.locationMetadataEnabled !== settingsStore.privacy.locationMetadataEnabled ||
    form.improveModelEnabled !== settingsStore.privacy.improveModelEnabled
  )
})

function savePrivacy() {
  if (!hasUnsavedChanges.value) return
  settingsStore.updatePrivacy({ ...form })
  showSuccessToast('Privacy settings saved', 'Your privacy preferences were updated')
}

function handleExportData() {
  showInfoToast('Export queued', 'Data export will be emailed when auth is fully enabled')
}

function toggleSharedChats() {
  form.sharedChats = form.sharedChats === 'private' ? 'team' : 'private'
}
</script>

<template>
  <div class="space-y-6">
    <SettingsSectionHeader
      title="Privacy"
      description="Control how data is retained and used in MintMine."
    />

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-secondary flex items-center justify-between gap-4">
        <div>
          <h3 class="text-base font-medium text-primary">Privacy controls</h3>
          <p class="text-sm text-secondary mt-0.5">
            Configure sharing and data preferences for your workspace.
          </p>
        </div>
        <button
          type="button"
          :disabled="!hasUnsavedChanges"
          class="shrink-0 px-4 py-2 rounded-lg bg-white text-black text-sm font-semibold transition-colors hover:bg-gray-100 disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:bg-white"
          @click="savePrivacy"
        >
          Save Changes
        </button>
      </div>

      <div class="p-5 lg:p-6 space-y-4">
        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3 rounded-lg border border-secondary bg-container px-4 py-3">
          <div>
            <p class="text-sm font-medium text-primary">Export data</p>
            <p class="text-xs text-secondary">Get a copy of account data and alert history.</p>
          </div>
          <button
            class="px-3 py-1.5 rounded-lg border border-secondary text-sm text-primary hover:bg-surface-hover transition-colors"
            @click="handleExportData"
          >
            Export
          </button>
        </div>

        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3 rounded-lg border border-secondary bg-container px-4 py-3">
          <div>
            <p class="text-sm font-medium text-primary">Shared chats</p>
            <p class="text-xs text-secondary">
              Current mode: {{ form.sharedChats === 'private' ? 'Private' : 'Team shared' }}
            </p>
          </div>
          <button
            class="px-3 py-1.5 rounded-lg border border-secondary text-sm text-primary hover:bg-surface-hover transition-colors"
            @click="toggleSharedChats"
          >
            Toggle
          </button>
        </div>

        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3 rounded-lg border border-secondary bg-container px-4 py-3">
          <div>
            <p class="text-sm font-medium text-primary">Location metadata</p>
            <p class="text-xs text-secondary">Use city/region signals to improve relevance.</p>
          </div>
          <SettingsToggle v-model="form.locationMetadataEnabled" />
        </div>

        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3 rounded-lg border border-secondary bg-container px-4 py-3">
          <div>
            <p class="text-sm font-medium text-primary">Help improve MintMine</p>
            <p class="text-xs text-secondary">Allow anonymous usage data to improve features.</p>
          </div>
          <SettingsToggle v-model="form.improveModelEnabled" />
        </div>
      </div>
    </section>
  </div>
</template>
