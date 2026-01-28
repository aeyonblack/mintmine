<script setup lang="ts">
/**
 * HeartbeatTypewriter
 *
 * Shared loader line with a beating heart + quirky typewriter words.
 */
import { ref, watchEffect } from 'vue'
import TypewriterText from '@/components/ui/TypewriterText.vue'

const props = withDefaults(
  defineProps<{
    words?: string[]
    duration?: number
    widthClass?: string
  }>(),
  {
    duration: 5500,
    widthClass: 'w-28',
  },
)

const defaultWords = [
  'Doodling',
  'Cooking',
  'Organizing',
  'Scouting',
  'Fanoogling',
  'Mining',
  'Tracking',
  'Baking',
  'Hunting',
  'Gathering',
  'Curating',
  'Discovering',
  'Foraging',
  'Spelunking',
  'Scavenging',
  'Excavating',
  'Prospecting',
  'Sniffing',
  'Brewing',
  'Conjuring',
  'Whispering',
  'Noodling',
  'Rummaging',
  'Sleuthing',
  'Snooping',
  'Trawling',
  'Unearthing',
  'Wrangling',
  'Fetching',
  'Combing',
]

function shuffle(array: string[]): string[] {
  const result = [...array]
  for (let i = result.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    const temp = result[i]!
    result[i] = result[j]!
    result[j] = temp
  }
  return result
}

const quirkWords = ref<string[]>([])

watchEffect(() => {
  const baseWords = props.words && props.words.length > 0 ? props.words : defaultWords
  quirkWords.value = shuffle(baseWords)
})
</script>

<template>
  <div class="flex items-center justify-center gap-1.5">
    <div class="flex-shrink-0">
      <svg
        class="w-5 h-5 animate-heartbeat-pulse"
        fill="currentColor"
        viewBox="0 0 24 24"
      >
        <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
      </svg>
    </div>

    <div
      class="text-base font-semibold text-center typewriter-glow"
      :class="props.widthClass"
    >
      <TypewriterText :words="quirkWords" :duration="props.duration" />
    </div>
  </div>
</template>

<style scoped>
@keyframes heartbeat-pulse {
  0% {
    transform: scale(1);
    color: #A3E635; /* mint */
  }
  5% {
    transform: scale(1.25);
    color: #BEF264; /* mint-glow */
  }
  10% {
    transform: scale(1);
    color: #A3E635;
  }
  15% {
    transform: scale(1.25);
    color: #BEF264;
  }
  20% {
    transform: scale(1);
    color: #84CC16; /* mint-dim */
  }
  30% {
    transform: scale(1);
    color: #A3E635;
  }
  35% {
    transform: scale(1.25);
    color: #BEF264;
  }
  40% {
    transform: scale(1);
    color: #A3E635;
  }
  45% {
    transform: scale(1.25);
    color: #BEF264;
  }
  50% {
    transform: scale(1);
    color: #84CC16;
  }
  60% {
    transform: scale(1);
    color: #A3E635;
  }
  65% {
    transform: scale(1.25);
    color: #BEF264;
  }
  70% {
    transform: scale(1);
    color: #A3E635;
  }
  75% {
    transform: scale(1.25);
    color: #BEF264;
  }
  80% {
    transform: scale(1);
    color: #84CC16;
  }
  90% {
    transform: scale(1);
    color: #A3E635;
  }
  95% {
    transform: scale(1.25);
    color: #BEF264;
  }
  100% {
    transform: scale(1);
    color: #A3E635;
  }
}

.animate-heartbeat-pulse {
  animation: heartbeat-pulse 5.5s ease-in-out infinite;
}

@keyframes text-glow-dim {
  0%, 100% {
    opacity: 0.7;
    text-shadow: none;
  }
  50% {
    opacity: 1;
    text-shadow: 0 0 8px rgba(163, 230, 53, 0.6), 0 0 16px rgba(163, 230, 53, 0.3);
  }
}

.typewriter-glow {
  animation: text-glow-dim 2s ease-in-out infinite;
  color: #A3E635; /* mint */
}
</style>
