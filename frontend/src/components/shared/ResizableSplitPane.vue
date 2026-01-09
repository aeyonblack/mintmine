<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'

const props = withDefaults(
  defineProps<{
    initialLeftWidth?: number
    minLeftWidth?: number
    maxLeftWidth?: number
    showCanvas?: boolean
  }>(),
  {
    initialLeftWidth: 420,
    minLeftWidth: 320,
    maxLeftWidth: 600,
    showCanvas: true,
  }
)

const leftWidth = ref(props.initialLeftWidth)
const isResizing = ref(false)
const containerRef = ref<HTMLElement | null>(null)

const startResize = (e: MouseEvent) => {
  e.preventDefault()
  isResizing.value = true
  document.body.style.cursor = 'col-resize'
  document.body.style.userSelect = 'none'
}

const stopResize = () => {
  isResizing.value = false
  document.body.style.cursor = ''
  document.body.style.userSelect = ''
}

const resize = (e: MouseEvent) => {
  if (!isResizing.value || !containerRef.value) return

  const containerRect = containerRef.value.getBoundingClientRect()
  const offsetX = e.clientX - containerRect.left

  leftWidth.value = Math.min(
    Math.max(offsetX, props.minLeftWidth),
    props.maxLeftWidth
  )
}

onMounted(() => {
  document.addEventListener('mousemove', resize)
  document.addEventListener('mouseup', stopResize)
})

onUnmounted(() => {
  document.removeEventListener('mousemove', resize)
  document.removeEventListener('mouseup', stopResize)
})

const leftStyle = computed(() => ({
  width: props.showCanvas ? `${leftWidth.value}px` : '100%',
  transition: isResizing.value ? 'none' : 'width 0.6s cubic-bezier(0.22, 1, 0.36, 1)',
}))
</script>

<template>
  <div ref="containerRef" class="flex h-full w-full relative overflow-hidden">
    <!-- Left Panel (Chat) -->
    <div
      class="h-full overflow-hidden flex-shrink-0"
      :style="leftStyle"
    >
      <slot name="left" />
    </div>

    <!-- Canvas Panel (Right) -->
    <Transition
      enter-active-class="transition-all duration-700 cubic-bezier(0.22, 1, 0.36, 1)"
      enter-from-class="opacity-0 translate-x-8 scale-[0.96]"
      enter-to-class="opacity-100 translate-x-0 scale-100"
      leave-active-class="transition-all duration-400 ease-in"
      leave-from-class="opacity-100 translate-x-0 scale-100"
      leave-to-class="opacity-0 translate-x-4 scale-[0.98]"
    >
      <div v-if="showCanvas" class="flex-1 flex h-full min-w-0">
        <!-- Resizable Divider -->
        <div
          class="w-[3px] h-full cursor-col-resize flex-shrink-0 group relative"
          @mousedown="startResize"
        >
          <div class="absolute inset-0 bg-transparent hover:bg-mint/20 transition-colors" />
          <div
            class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-1 h-8 rounded-full transition-all duration-200"
            :class="isResizing ? 'bg-mint h-16' : 'bg-strata-600 group-hover:bg-mint group-hover:h-12'"
          />
        </div>

        <!-- Canvas Content -->
        <div class="flex-1 h-full p-3 pl-0 min-w-0">
          <slot name="right" />
        </div>
      </div>
    </Transition>
  </div>
</template>
