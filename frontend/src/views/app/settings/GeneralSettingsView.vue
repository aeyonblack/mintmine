<script setup lang="ts">
import { reactive, watch } from 'vue'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const { success: showSuccessToast } = useToast()

const form = reactive({
  fullName: '',
  preferredName: '',
  workFunction: '',
  personalPreferences: '',
})

const workFunctions = [
  'Founder / Entrepreneur',
  'Product',
  'Engineering',
  'Growth / Marketing',
  'Operations',
  'Research',
]

watch(
  () => settingsStore.profile,
  (profile) => {
    form.fullName = profile.fullName
    form.preferredName = profile.preferredName
    form.workFunction = profile.workFunction
    form.personalPreferences = profile.personalPreferences
  },
  { immediate: true, deep: true },
)

function saveProfile() {
  settingsStore.updateProfile({ ...form })
  showSuccessToast('Settings saved', 'Profile preferences updated')
}
</script>

<template>
  <div class="space-y-6">
    <SettingsSectionHeader
      title="General"
      description="Manage your profile details."
    />

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-secondary flex items-center justify-between gap-3">
        <div>
          <h3 class="text-base font-medium text-primary">Profile</h3>
          <p class="text-sm text-secondary">Visible profile fields and response context.</p>
        </div>
        <button
          type="button"
          class="px-4 py-2 rounded-lg bg-info text-primary text-sm font-semibold hover:bg-info-dark transition-colors"
          @click="saveProfile"
        >
          Save
        </button>
      </div>

      <div class="p-5 lg:p-6 space-y-6">
        <div class="grid grid-cols-1 xl:grid-cols-[1fr,360px] gap-4">
          <label class="space-y-2 block">
            <span class="text-sm text-secondary">Full name</span>
            <div class="flex items-center gap-2">
              <div
                class="h-11 w-11 rounded-lg border border-secondary bg-container text-primary flex items-center justify-center text-sm font-semibold"
              >
                {{ form.fullName.slice(0, 1).toUpperCase() || 'M' }}
              </div>
              <input
                v-model="form.fullName"
                type="text"
                class="flex-1 h-11 rounded-lg border border-secondary bg-container px-3 text-sm text-primary placeholder:text-tertiary focus:outline-none focus:border-info"
                placeholder="Your full name"
              />
            </div>
          </label>

          <label class="space-y-2 block">
            <span class="text-sm text-secondary">Preferred name</span>
            <input
              v-model="form.preferredName"
              type="text"
              class="w-full h-11 rounded-lg border border-secondary bg-container px-3 text-sm text-primary placeholder:text-tertiary focus:outline-none focus:border-info"
              placeholder="What MintMine should call you"
            />
          </label>
        </div>

        <label class="space-y-2 block">
          <span class="text-sm text-secondary">What best describes your work?</span>
          <select
            v-model="form.workFunction"
            class="w-full h-11 rounded-lg border border-secondary bg-container px-3 text-sm text-primary focus:outline-none focus:border-info"
          >
            <option value="" disabled>Select your work function</option>
            <option v-for="item in workFunctions" :key="item" :value="item">{{ item }}</option>
          </select>
        </label>
      </div>
    </section>
  </div>
</template>
