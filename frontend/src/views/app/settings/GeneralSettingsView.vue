<script setup lang="ts">
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import { avatarList, getAvatarUrl } from '@/utils/avatars'

const authStore = useAuthStore()
const { error: showErrorToast, success: showSuccessToast } = useToast()

const form = reactive({
  fullName: '',
  preferredName: '',
  workFunction: '',
  avatar: null as string | null,
})

const isSaving = ref(false)
const workFunctionOpen = ref(false)
const workFunctionButtonRef = ref<HTMLElement | null>(null)
const workFunctionMenuRef = ref<HTMLElement | null>(null)
const workFunctionPopupPos = ref({ top: 0, left: 0, width: 280, maxHeight: 320 })

const workFunctions = [
  'Founder / Entrepreneur',
  'Product',
  'Engineering',
  'Growth / Marketing',
  'Operations',
  'Research',
]

function normalizeNullable(value: string | null | undefined): string | null {
  if (!value) return null
  const trimmed = value.trim()
  return trimmed ? trimmed : null
}

watch(
  () => authStore.appUser,
  (appUser) => {
    form.fullName = appUser?.full_name ?? ''
    form.preferredName = appUser?.preferred_name ?? ''
    form.workFunction = appUser?.work_function ?? ''
    form.avatar = appUser?.avatar_id ?? null
  },
  { immediate: true, deep: true },
)

const currentAvatarUrl = computed(() => {
  const selectedAvatar = getAvatarUrl(form.avatar)
  if (selectedAvatar) return selectedAvatar
  return authStore.appUser?.avatar_url || null
})

const initials = computed(() => {
  const base = form.preferredName || form.fullName || authStore.userEmail || 'M'
  return base.slice(0, 1).toUpperCase()
})

const selectedWorkFunctionLabel = computed(() => form.workFunction || 'Select your work function')

const hasUnsavedChanges = computed(() => {
  return (
    normalizeNullable(form.fullName) !== normalizeNullable(authStore.appUser?.full_name) ||
    normalizeNullable(form.preferredName) !== normalizeNullable(authStore.appUser?.preferred_name) ||
    normalizeNullable(form.workFunction) !== normalizeNullable(authStore.appUser?.work_function) ||
    (form.avatar ?? null) !== (authStore.appUser?.avatar_id ?? null)
  )
})

function cycleAvatar() {
  const currentIndex = avatarList.indexOf(form.avatar)
  const nextIndex = (currentIndex + 1) % avatarList.length
  form.avatar = avatarList[nextIndex] ?? null
}

function updateWorkFunctionPopupPosition() {
  if (!workFunctionButtonRef.value) return
  const rect = workFunctionButtonRef.value.getBoundingClientRect()
  const top = rect.bottom + 8
  const availableHeight = window.innerHeight - top - 16
  workFunctionPopupPos.value = {
    top,
    left: rect.left,
    width: Math.max(rect.width, 280),
    maxHeight: Math.max(Math.min(availableHeight, 320), 180),
  }
}

function openWorkFunctionDropdown() {
  updateWorkFunctionPopupPosition()
  workFunctionOpen.value = true
}

function closeWorkFunctionDropdown() {
  workFunctionOpen.value = false
}

function toggleWorkFunctionDropdown() {
  if (workFunctionOpen.value) {
    closeWorkFunctionDropdown()
    return
  }
  openWorkFunctionDropdown()
}

function selectWorkFunction(value: string) {
  form.workFunction = value
  closeWorkFunctionDropdown()
}

function handleDocumentClick(event: MouseEvent) {
  const target = event.target as Node | null
  if (!target) return
  if (workFunctionButtonRef.value?.contains(target)) return
  if (workFunctionMenuRef.value?.contains(target)) return
  closeWorkFunctionDropdown()
}

function handleViewportChange() {
  if (!workFunctionOpen.value) return
  updateWorkFunctionPopupPosition()
}

onBeforeUnmount(() => {
  document.removeEventListener('mousedown', handleDocumentClick)
  window.removeEventListener('resize', handleViewportChange)
  window.removeEventListener('scroll', handleViewportChange, true)
})

watch(workFunctionOpen, (open) => {
  if (open) {
    document.addEventListener('mousedown', handleDocumentClick)
    window.addEventListener('resize', handleViewportChange)
    window.addEventListener('scroll', handleViewportChange, true)
  } else {
    document.removeEventListener('mousedown', handleDocumentClick)
    window.removeEventListener('resize', handleViewportChange)
    window.removeEventListener('scroll', handleViewportChange, true)
  }
})

async function saveProfile() {
  if (!hasUnsavedChanges.value || isSaving.value) return
  isSaving.value = true
  try {
    await authStore.updateProfile({
      full_name: normalizeNullable(form.fullName),
      preferred_name: normalizeNullable(form.preferredName),
      work_function: normalizeNullable(form.workFunction),
      avatar_id: form.avatar ?? null,
    })
    showSuccessToast('Settings saved', 'Profile preferences updated')
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Unable to save profile right now'
    showErrorToast('Save failed', message)
  } finally {
    isSaving.value = false
  }
}
</script>

<template>
  <div class="space-y-6">
    <SettingsSectionHeader
      title="General Profile"
      description="Manage your identity and how MintMine addresses you."
    />

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-secondary flex items-center justify-between gap-4">
        <div>
          <h3 class="text-base font-medium text-primary">Personal information</h3>
          <p class="text-sm text-secondary mt-0.5">
            Visible profile fields and response context.
          </p>
        </div>
        <button
          type="button"
          :disabled="!hasUnsavedChanges || isSaving"
          class="shrink-0 px-4 py-2 rounded-lg bg-white text-black text-sm font-semibold transition-colors hover:bg-gray-100 disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:bg-white"
          @click="saveProfile"
        >
          {{ isSaving ? 'Saving...' : 'Save Changes' }}
        </button>
      </div>

      <div class="p-5 lg:p-6 space-y-6">
        <div class="flex items-center gap-4">
          <button
            type="button"
            @click="cycleAvatar"
            class="relative flex h-14 w-14 items-center justify-center rounded-full border border-secondary bg-container overflow-hidden focus:outline-none focus:ring-2 focus:ring-info/30"
            title="Change avatar"
          >
            <template v-if="currentAvatarUrl">
              <img :src="currentAvatarUrl" alt="Avatar" class="h-full w-full object-cover" />
            </template>
            <template v-else>
              <span class="text-lg font-semibold text-primary">{{ initials }}</span>
            </template>
            <span
              class="absolute inset-x-0 bottom-0 bg-black/60 text-[10px] text-white leading-5 uppercase tracking-wide"
              >Edit</span
            >
          </button>

          <div class="flex-1 min-w-0">
            <p class="text-sm font-medium text-primary">Profile avatar</p>
            <p class="text-xs text-secondary">Used in your workspace and settings views.</p>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <label class="space-y-2 block">
            <span class="text-sm font-medium text-secondary">Full name</span>
            <input
              v-model="form.fullName"
              type="text"
              class="w-full h-11 rounded-lg border border-secondary bg-container px-3.5 text-sm text-primary placeholder:text-tertiary focus:outline-none focus:border-info/40"
              placeholder="Your full name"
            />
          </label>
          <label class="space-y-2 block">
            <span class="text-sm font-medium text-secondary">Preferred name</span>
            <input
              v-model="form.preferredName"
              type="text"
              class="w-full h-11 rounded-lg border border-secondary bg-container px-3.5 text-sm text-primary placeholder:text-tertiary focus:outline-none focus:border-info/40"
              placeholder="What MintMine should call you"
            />
          </label>
        </div>

        <div class="space-y-2 block max-w-[520px]">
          <span class="text-sm font-medium text-secondary">Work function</span>
          <button
            ref="workFunctionButtonRef"
            type="button"
            class="w-full h-11 rounded-lg border border-secondary bg-container px-3.5 text-sm text-left text-primary flex items-center justify-between gap-3 focus:outline-none focus:border-info/40"
            @click="toggleWorkFunctionDropdown"
          >
            <span :class="form.workFunction ? 'text-primary' : 'text-tertiary'">
              {{ selectedWorkFunctionLabel }}
            </span>
            <svg
              class="h-4 w-4 text-tertiary transition-transform"
              :class="workFunctionOpen ? 'rotate-180' : ''"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
            </svg>
          </button>
        </div>
      </div>
    </section>
  </div>

  <Teleport to="body">
    <div
      v-if="workFunctionOpen"
      ref="workFunctionMenuRef"
      class="fixed z-[90] rounded-lg border border-secondary bg-surface overflow-auto"
      :style="{
        top: `${workFunctionPopupPos.top}px`,
        left: `${workFunctionPopupPos.left}px`,
        width: `${workFunctionPopupPos.width}px`,
        maxHeight: `${workFunctionPopupPos.maxHeight}px`,
      }"
    >
      <button
        type="button"
        class="w-full px-3.5 py-2.5 text-left text-sm transition-colors border-b border-secondary/70"
        :class="!form.workFunction ? 'bg-container text-primary' : 'text-secondary hover:bg-container'"
        @click="selectWorkFunction('')"
      >
        Not set
      </button>
      <button
        v-for="item in workFunctions"
        :key="item"
        type="button"
        class="w-full px-3.5 py-2.5 text-left text-sm transition-colors"
        :class="
          form.workFunction === item
            ? 'bg-container text-primary'
            : 'text-secondary hover:bg-container hover:text-primary'
        "
        @click="selectWorkFunction(item)"
      >
        {{ item }}
      </button>
    </div>
  </Teleport>
</template>
