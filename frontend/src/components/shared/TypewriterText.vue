<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

const props = withDefaults(
  defineProps<{
    words: string[]
    typingSpeed?: number
    deletingSpeed?: number
    pauseDuration?: number
  }>(),
  {
    typingSpeed: 1000,
    deletingSpeed: 1000,
    pauseDuration: 3000,
  },
)

const displayText = ref('')
const isTyping = ref(true)
const currentWordIndex = ref(0)

let timeoutId: ReturnType<typeof setTimeout> | null = null

const typeWord = () => {
  const currentWord = props.words[currentWordIndex.value]
  if (!currentWord) return

  if (isTyping.value) {
    // Typing phase
    if (displayText.value.length < currentWord.length) {
      displayText.value = currentWord.slice(0, displayText.value.length + 1)
      timeoutId = setTimeout(typeWord, props.typingSpeed)
    } else {
      // Finished typing, pause before deleting
      isTyping.value = false
      timeoutId = setTimeout(typeWord, props.pauseDuration)
    }
  } else {
    // Deleting phase
    if (displayText.value.length > 0) {
      displayText.value = displayText.value.slice(0, -1)
      timeoutId = setTimeout(typeWord, props.deletingSpeed)
    } else {
      // Finished deleting, move to next word
      isTyping.value = true
      currentWordIndex.value = (currentWordIndex.value + 1) % props.words.length
      timeoutId = setTimeout(typeWord, props.typingSpeed)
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
      class="inline-block w-[3px] h-[0.9em] bg-current ml-1 animate-blink"
      aria-hidden="true"
    ></span>
  </span>
</template>

<style scoped>
@keyframes blink {
  0%,
  50% {
    opacity: 1;
  }
  51%,
  100% {
    opacity: 0;
  }
}

.animate-blink {
  animation: blink 1s step-end infinite;
}
</style>
