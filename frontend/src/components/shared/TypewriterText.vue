<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'

const props = withDefaults(
  defineProps<{
    words: string[]
    typingSpeed?: number
    deletingSpeed?: number
    pauseDuration?: number
  }>(),
  {
    typingSpeed: 100,
    deletingSpeed: 50,
    pauseDuration: 2000,
  },
)

const displayText = ref('')
const isTyping = ref(true)
const isActive = ref(false) // True when actively typing/deleting
const currentWordIndex = ref(0)

let timeoutId: ReturnType<typeof setTimeout> | null = null

// Cursor should be solid when typing, blinking when idle
const cursorClass = computed(() =>
  isActive.value ? 'cursor-solid' : 'cursor-blink'
)

const typeWord = () => {
  const currentWord = props.words[currentWordIndex.value]
  if (!currentWord) return

  if (isTyping.value) {
    // Typing phase
    if (displayText.value.length < currentWord.length) {
      isActive.value = true
      displayText.value = currentWord.slice(0, displayText.value.length + 1)
      timeoutId = setTimeout(typeWord, props.typingSpeed)
    } else {
      // Finished typing, pause before deleting
      isActive.value = false
      isTyping.value = false
      timeoutId = setTimeout(typeWord, props.pauseDuration)
    }
  } else {
    // Deleting phase
    if (displayText.value.length > 0) {
      isActive.value = true
      displayText.value = displayText.value.slice(0, -1)
      timeoutId = setTimeout(typeWord, props.deletingSpeed)
    } else {
      // Finished deleting, move to next word
      isActive.value = false
      isTyping.value = true
      currentWordIndex.value = (currentWordIndex.value + 1) % props.words.length
      timeoutId = setTimeout(typeWord, 500)
    }
  }
}

onMounted(() => {
  typeWord()
})

onUnmounted(() => {
  if (timeoutId) {
    clearTimeout(timeoutId)
  }
})
</script>

<template>
  <span class="inline-flex items-baseline">
    <span>{{ displayText }}</span>
    <span
      class="inline-block w-[3px] h-[1em] bg-mint ml-0.5 rounded-sm"
      :class="cursorClass"
      aria-hidden="true"
    ></span>
  </span>
</template>

<style scoped>
@keyframes blink {
  0%, 50% {
    opacity: 1;
  }
  50.1%, 100% {
    opacity: 0;
  }
}

.cursor-blink {
  animation: blink 530ms ease-in-out infinite;
}

.cursor-solid {
  opacity: 1;
  animation: none;
}
</style>
