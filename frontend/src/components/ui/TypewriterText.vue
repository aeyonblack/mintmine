<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

const props = withDefaults(
  defineProps<{
    words: string[]
    duration?: number
  }>(),
  {
    duration: 3500,
  },
)

const currentIndex = ref(0)
const isTransitioning = ref(false)

let intervalId: ReturnType<typeof setInterval> | null = null

const cycleWord = () => {
  isTransitioning.value = true

  setTimeout(() => {
    currentIndex.value = (currentIndex.value + 1) % props.words.length

    // Small delay before removing transition class for enter animation
    setTimeout(() => {
      isTransitioning.value = false
    }, 50)
  }, 400)
}

onMounted(() => {
  intervalId = setInterval(cycleWord, props.duration)
})

onUnmounted(() => {
  if (intervalId) {
    clearInterval(intervalId)
  }
})
</script>

<template>
  <span class="word-cycle">
    <span
      class="word"
      :class="{ 'word-exit': isTransitioning }"
    >
      <span class="word-bg"></span>
      <span class="word-text">{{ words[currentIndex] }}</span>
    </span>
  </span>
</template>

<style scoped>
.word-cycle {
  display: inline-block;
  position: relative;
}

.word {
  display: inline-block;
  position: relative;
  padding: 0.05em 0.25em;
  margin: -0.05em -0.1em;
}

.word-bg {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    135deg,
    rgba(163, 230, 53, 0.12) 0%,
    rgba(190, 242, 100, 0.08) 50%,
    rgba(132, 204, 22, 0.12) 100%
  );
  border-radius: 0.15em;
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(163, 230, 53, 0.15);
  box-shadow:
    0 2px 16px rgba(163, 230, 53, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.06);
  transition:
    transform 0.4s cubic-bezier(0.32, 0, 0.67, 0),
    opacity 0.4s cubic-bezier(0.32, 0, 0.67, 0);
}

.word-text {
  position: relative;
  z-index: 1;
  background: linear-gradient(to right, #A3E635, #BEF264, #84CC16);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  transition:
    transform 0.4s cubic-bezier(0.32, 0, 0.67, 0),
    opacity 0.4s cubic-bezier(0.32, 0, 0.67, 0),
    filter 0.4s cubic-bezier(0.32, 0, 0.67, 0);
}

.word-exit .word-text {
  opacity: 0;
  transform: translateY(-12px);
  filter: blur(6px);
}

.word-exit .word-bg {
  opacity: 0;
  transform: translateY(-6px) scaleY(0.9);
}
</style>
