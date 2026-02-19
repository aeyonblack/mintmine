<script setup lang="ts">
import { reactive, watch } from 'vue'
import { ChevronRight } from 'lucide-vue-next'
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

function savePrivacy() {
  settingsStore.updatePrivacy({ ...form })
  showSuccessToast('Privacy settings saved', 'Your privacy preferences were updated')
}

function handleExportData() {
  showInfoToast('Export queued', 'Data export will be emailed when auth is fully enabled')
}

function handleManageSharedChats() {
  form.sharedChats = form.sharedChats === 'private' ? 'team' : 'private'
}
</script>

<template>
  <div class="space-y-6">
    <SettingsSectionHeader
      title="Privacy"
      description="Control how data is retained and used in MintMine."
    />

    <section class="rounded-xl border border-secondary bg-surface/50 p-5 lg:p-6 space-y-6">
      <div class="space-y-1.5">
        <h3 class="text-base font-medium text-primary">Data transparency</h3>
        <p class="text-sm text-secondary">
          Learn how MintMine handles data and protects user information across alert workflows.
        </p>
      </div>

      <div class="space-y-2">
        <button
          class="w-full px-3.5 py-3 rounded-lg border border-secondary bg-container text-left text-sm text-primary hover:bg-surface-hover transition-colors inline-flex items-center justify-between"
        >
          <span>How we protect your data</span>
          <ChevronRight :size="16" class="text-tertiary" />
        </button>
        <button
          class="w-full px-3.5 py-3 rounded-lg border border-secondary bg-container text-left text-sm text-primary hover:bg-surface-hover transition-colors inline-flex items-center justify-between"
        >
          <span>How we use your data</span>
          <ChevronRight :size="16" class="text-tertiary" />
        </button>
      </div>

      <div class="pt-2 border-t border-secondary space-y-4">
        <h3 class="text-base font-medium text-primary">Privacy controls</h3>

        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
          <div>
            <p class="text-sm font-medium text-primary">Export data</p>
            <p class="text-xs text-secondary">Get an export of your account data and alert history.</p>
          </div>
          <button
            class="px-3.5 py-2 rounded-lg border border-secondary text-sm text-primary hover:bg-surface-hover transition-colors"
            @click="handleExportData"
          >
            Export data
          </button>
        </div>

        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
          <div>
            <p class="text-sm font-medium text-primary">Shared chats</p>
            <p class="text-xs text-secondary">
              Current mode:
              <span class="text-primary font-medium">{{
                form.sharedChats === 'private' ? 'Private' : 'Team shared'
              }}</span>
            </p>
          </div>
          <button
            class="px-3.5 py-2 rounded-lg border border-secondary text-sm text-primary hover:bg-surface-hover transition-colors"
            @click="handleManageSharedChats"
          >
            Manage
          </button>
        </div>

        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
          <div>
            <p class="text-sm font-medium text-primary">Location metadata</p>
            <p class="text-xs text-secondary">Use coarse location (city/region) to improve relevance.</p>
          </div>
          <SettingsToggle v-model="form.locationMetadataEnabled" />
        </div>

        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
          <div>
            <p class="text-sm font-medium text-primary">Help improve MintMine</p>
            <p class="text-xs text-secondary">Allow anonymous usage data to improve features.</p>
          </div>
          <SettingsToggle v-model="form.improveModelEnabled" />
        </div>
      </div>

      <div class="pt-1 flex justify-end">
        <button
          class="px-4 py-2 rounded-lg bg-info text-primary text-sm font-semibold hover:bg-info-dark transition-colors"
          @click="savePrivacy"
        >
          Save changes
        </button>
      </div>
    </section>
  </div>
</template>
