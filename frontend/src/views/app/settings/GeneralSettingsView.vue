<script setup lang="ts">
import { reactive, watch, computed } from 'vue'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'
import { avatarList, getAvatarUrl } from '@/utils/avatars'
import { RefreshCw } from 'lucide-vue-next'

const settingsStore = useSettingsStore()
const { success: showSuccessToast } = useToast()

const form = reactive({
  fullName: '',
  preferredName: '',
  workFunction: '',
  personalPreferences: '',
  avatar: null as string | null,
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
    form.avatar = profile.avatar ?? null
  },
  { immediate: true, deep: true },
)

const currentAvatarUrl = computed(() => getAvatarUrl(form.avatar))
const initials = computed(() => form.fullName.slice(0, 1).toUpperCase() || 'M')

function cycleAvatar() {
  const currentIndex = avatarList.indexOf(form.avatar)
  const nextIndex = (currentIndex + 1) % avatarList.length
  form.avatar = avatarList[nextIndex] ?? null
}

function saveProfile() {
  settingsStore.updateProfile({ ...form })
  showSuccessToast('Settings saved', 'Profile preferences updated')
}
</script>

<template>
  <div class="space-y-8 font-sans">
    <SettingsSectionHeader
      title="General Profile"
      description="Manage your identity and how MintMine addresses you."
    />

    <section
      class="rounded-2xl border border-[var(--color-strata-800)] bg-[var(--color-strata-900)] shadow-sm overflow-hidden"
    >
      <!-- Header Area -->
      <div
        class="px-6 py-5 border-b border-[var(--color-strata-800)] flex items-center justify-between gap-4 bg-[var(--color-strata-950)]/30"
      >
        <div>
          <h3 class="text-base font-semibold text-[var(--text-primary)]">Personal Information</h3>
          <p class="text-sm text-[var(--text-secondary)] mt-0.5">
            Visible profile fields and response context.
          </p>
        </div>
        <button
          type="button"
          class="shrink-0 px-5 py-2.5 rounded-xl bg-white text-black text-sm font-semibold hover:bg-gray-100 transition-all hover:scale-[1.02] active:scale-[0.98]"
          @click="saveProfile"
        >
          Save Changes
        </button>
      </div>

      <!-- Form Area -->
      <div class="p-6 space-y-8">
        <!-- Avatar and Names -->
        <div class="grid grid-cols-1 xl:grid-cols-[auto,1fr,1fr] gap-6 items-start">
          <!-- Avatar Selector -->
          <div class="space-y-3">
            <span class="block text-sm font-medium text-[var(--text-secondary)]">Avatar</span>
            <button
              type="button"
              @click="cycleAvatar"
              class="group relative flex h-20 w-20 items-center justify-center rounded-2xl border border-[var(--color-strata-700)] bg-[var(--color-strata-950)] overflow-hidden transition-all hover:border-[var(--color-mint)] hover:shadow-[0_0_15px_rgba(163,230,53,0.15)] focus:outline-none focus:ring-2 focus:ring-[var(--color-mint)]/50"
              title="Click to change avatar"
            >
              <template v-if="currentAvatarUrl">
                <img
                  :src="currentAvatarUrl"
                  alt="Avatar"
                  class="h-full w-full object-cover transition-transform group-hover:scale-105"
                />
              </template>
              <template v-else>
                <span
                  class="text-2xl font-bold text-[var(--text-primary)] group-hover:text-[var(--color-mint)] transition-colors"
                  >{{ initials }}</span
                >
              </template>

              <!-- Hover Overlay -->
              <div
                class="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 flex items-center justify-center transition-opacity backdrop-blur-[2px]"
              >
                <RefreshCw class="w-5 h-5 text-white" />
              </div>
            </button>
            <p class="text-[11px] text-[var(--text-muted)] text-center">Click to cycle</p>
          </div>

          <!-- Full Name -->
          <label class="space-y-2 block">
            <span class="text-sm font-medium text-[var(--text-secondary)]">Full name</span>
            <input
              v-model="form.fullName"
              type="text"
              class="w-full h-11 rounded-xl border border-[var(--color-strata-700)] bg-[var(--color-strata-950)] px-4 text-sm text-[var(--text-primary)] placeholder:text-[var(--text-tertiary)] focus:outline-none focus:border-[var(--color-mint)] focus:ring-1 focus:ring-[var(--color-mint)] transition-all"
              placeholder="Your full name"
            />
          </label>

          <!-- Preferred Name -->
          <label class="space-y-2 block">
            <span class="text-sm font-medium text-[var(--text-secondary)]">Preferred name</span>
            <input
              v-model="form.preferredName"
              type="text"
              class="w-full h-11 rounded-xl border border-[var(--color-strata-700)] bg-[var(--color-strata-950)] px-4 text-sm text-[var(--text-primary)] placeholder:text-[var(--text-tertiary)] focus:outline-none focus:border-[var(--color-mint)] focus:ring-1 focus:ring-[var(--color-mint)] transition-all"
              placeholder="What MintMine should call you"
            />
          </label>
        </div>

        <hr class="border-[var(--color-strata-800)]" />

        <!-- Work Function -->
        <label class="space-y-2 block max-w-xl">
          <span class="text-sm font-medium text-[var(--text-secondary)]"
            >What best describes your work?</span
          >
          <div class="relative">
            <select
              v-model="form.workFunction"
              class="w-full h-11 appearance-none rounded-xl border border-[var(--color-strata-700)] bg-[var(--color-strata-950)] px-4 text-sm text-[var(--text-primary)] focus:outline-none focus:border-[var(--color-mint)] focus:ring-1 focus:ring-[var(--color-mint)] transition-all cursor-pointer"
            >
              <option value="" disabled>Select your work function</option>
              <option v-for="item in workFunctions" :key="item" :value="item">{{ item }}</option>
            </select>
            <!-- Custom select dropdown arrow -->
            <div
              class="pointer-events-none absolute inset-y-0 right-0 flex items-center px-4 text-[var(--text-muted)]"
            >
              <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M19 9l-7 7-7-7"
                />
              </svg>
            </div>
          </div>
        </label>
      </div>
    </section>
  </div>
</template>
