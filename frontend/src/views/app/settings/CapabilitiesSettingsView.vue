<script setup lang="ts">
import { reactive, watch } from 'vue'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import SettingsToggle from '@/components/settings/SettingsToggle.vue'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const { success: showSuccessToast } = useToast()

const form = reactive({
  realtimeSuggestionsEnabled: true,
  autoSummariesEnabled: false,
  smartDigestEnabled: true,
})

watch(
  () => settingsStore.capabilities,
  (capabilities) => {
    form.realtimeSuggestionsEnabled = capabilities.realtimeSuggestionsEnabled
    form.autoSummariesEnabled = capabilities.autoSummariesEnabled
    form.smartDigestEnabled = capabilities.smartDigestEnabled
  },
  { immediate: true, deep: true },
)

function saveCapabilities() {
  settingsStore.updateCapabilities({ ...form })
  showSuccessToast('Capabilities saved', 'Capability preferences updated')
}
</script>

<template>
  <div class="space-y-6">
    <SettingsSectionHeader
      title="Capabilities"
      description="Choose which assistant capabilities are enabled in your workspace."
    />

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 flex flex-col md:flex-row md:items-center md:justify-between gap-3 border-b border-secondary">
        <div>
          <p class="text-sm font-medium text-primary">Realtime suggestions</p>
          <p class="text-xs text-secondary">Recommend likely next actions while you browse results.</p>
        </div>
        <SettingsToggle v-model="form.realtimeSuggestionsEnabled" />
      </div>

      <div class="px-5 lg:px-6 py-4 flex flex-col md:flex-row md:items-center md:justify-between gap-3 border-b border-secondary">
        <div>
          <p class="text-sm font-medium text-primary">Auto summaries</p>
          <p class="text-xs text-secondary">Generate short summaries after each alert run.</p>
        </div>
        <SettingsToggle v-model="form.autoSummariesEnabled" />
      </div>

      <div class="px-5 lg:px-6 py-4 flex flex-col md:flex-row md:items-center md:justify-between gap-3 border-b border-secondary">
        <div>
          <p class="text-sm font-medium text-primary">Smart digest</p>
          <p class="text-xs text-secondary">Bundle high-signal findings into periodic digest messages.</p>
        </div>
        <SettingsToggle v-model="form.smartDigestEnabled" />
      </div>

      <div class="px-5 lg:px-6 py-4 flex justify-end">
        <button
          class="px-4 py-2 rounded-lg bg-info text-primary text-sm font-semibold hover:bg-info-dark transition-colors"
          @click="saveCapabilities"
        >
          Save changes
        </button>
      </div>
    </section>
  </div>
</template>
