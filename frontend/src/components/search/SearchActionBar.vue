<script setup lang="ts">
import { computed, onMounted, onBeforeUnmount, ref } from 'vue'
import { Bell, BellRing, ChevronDown, Check, PanelRight } from 'lucide-vue-next'

const props = defineProps<{
  hasResults: boolean
  sortOptions: string[]
  isTracking: boolean
  currentSort: string
  canvasOpen?: boolean
}>()

const emit = defineEmits<{
  (e: 'toggle-track', value: boolean): void
  (e: 'toggle-canvas'): void
  (e: 'update:isTracking', value: boolean): void
  (e: 'update:currentSort', value: string): void
}>()

const isTracking = computed(() => props.isTracking)
const currentSort = computed(() => props.currentSort)

const sortDropdownOpen = ref(false)
const sortPopupPos = ref({ top: 0, left: 0 })
const sortButtonRef = ref<HTMLElement | null>(null)

const toggleSortDropdown = () => {
  if (!sortButtonRef.value) return

  if (!sortDropdownOpen.value) {
    const rect = sortButtonRef.value.getBoundingClientRect()
    sortPopupPos.value = {
      top: rect.bottom + 10,
      left: rect.left,
    }
  }

  sortDropdownOpen.value = !sortDropdownOpen.value
}

const selectSortOption = (option: string) => {
  emit('update:currentSort', option)
  sortDropdownOpen.value = false
}

const handleToggleTracking = () => {
  const nextValue = !props.isTracking
  emit('update:isTracking', nextValue)
  emit('toggle-track', nextValue)
}

const handleClickOutside = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (!target.closest('.dropdown-sort')) {
    sortDropdownOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<template>
  <Transition
    enter-active-class="transition-all duration-600 ease-out"
    leave-active-class="transition-all duration-300 ease-out"
    enter-from-class="opacity-0 -translate-y-4"
    leave-to-class="opacity-0 translate-y-2"
  >
    <div
      v-if="hasResults"
      class="flex items-center justify-between gap-3 pt-6 pb-4 border-b border-subtle"
    >
      <!-- Left: Track Keywords -->
      <button
        @click="handleToggleTracking"
        class="flex items-center gap-2 px-4 py-2 rounded-xl transition-all"
        :class="
          isTracking
            ? 'bg-strata-700 text-yellow-300'
            : 'text-secondary hover:text-primary hover:bg-strata-700'
        "
      >
        <Bell v-if="!isTracking" :size="16" />
        <BellRing v-else :size="16" />
        <span class="text-sm font-medium">Track</span>
      </button>

      <!-- Right: Sort and Filter -->
      <div class="flex items-center gap-2">
        <!-- Sort Dropdown -->
        <div class="relative dropdown-sort">
          <button
            ref="sortButtonRef"
            @click.stop="toggleSortDropdown"
            class="flex items-center gap-2 px-4 py-2 rounded-xl hover:bg-elevated text-secondary hover:text-primary transition-all"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <path d="m3 16 4 4 4-4" />
              <path d="M7 20V4" />
              <path d="m21 8-4-4-4 4" />
              <path d="M17 4v16" />
            </svg>
            <span class="text-sm font-medium">{{ currentSort }}</span>
            <ChevronDown :size="14" />
          </button>

          <!-- Sort Dropdown Menu -->
          <Teleport to="body">
            <div
              v-if="sortDropdownOpen"
              class="dropdown-sort fixed w-56 bg-elevated rounded-2xl shadow-2xl overflow-hidden z-100"
              :style="{
                top: `${sortPopupPos.top}px`,
                left: `${sortPopupPos.left}px`,
              }"
            >
              <div class="p-2 space-y-1">
                <button
                  v-for="option in props.sortOptions"
                  :key="option"
                  @click.stop="selectSortOption(option)"
                  class="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl text-left transition-all hover:bg-strata-700 hover:text-primary text-secondary"
                >
                  <span class="text-sm flex-1 font-medium">{{ option }}</span>
                  <Check
                    v-if="currentSort === option"
                    :size="16"
                    class="text-info shrink-0"
                  />
                </button>
              </div>
            </div>
          </Teleport>
        </div>

        <!-- Canvas Button (icon only) -->
        <button
          @click="emit('toggle-canvas')"
          class="w-9 h-9 rounded-xl flex items-center justify-center transition-all"
          :class="[
            canvasOpen 
              ? 'bg-strata-800 text-mint' 
              : 'bg-strata-800 hover:bg-strata-700 text-secondary hover:text-primary'
          ]"
          aria-label="Toggle canvas"
        >
          <PanelRight :size="18" />
        </button>
      </div>
    </div>
  </Transition>
</template>

