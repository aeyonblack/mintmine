import { ref } from 'vue'
import { defineStore } from 'pinia'

export const useLayoutStore = defineStore('layout', () => {
  const isLeftSidebarOpen = ref(true)
  const isMobileSidebarOpen = ref(false)
  const isRightSidebarOpen = ref(false)

  // Actions
  function toggleLeftSidebar() {
    isLeftSidebarOpen.value = !isLeftSidebarOpen.value
  }

  function toggleRightSidebar() {
    isRightSidebarOpen.value = !isRightSidebarOpen.value
  }

  function toggleMobileSidebar() {
    isMobileSidebarOpen.value = !isMobileSidebarOpen.value
  }

  function closeMobileSidebar() {
    isMobileSidebarOpen.value = false
  }

  function openMobileSidebar() {
    isMobileSidebarOpen.value = true
  }

  return {
    isLeftSidebarOpen,
    isMobileSidebarOpen,
    isRightSidebarOpen,
    toggleLeftSidebar,
    toggleRightSidebar,
    toggleMobileSidebar,
    closeMobileSidebar,
    openMobileSidebar
  }
})
