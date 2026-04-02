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
    variant?: 'mint' | 'blue'
  }>(),
  {
    duration: 5500,
    widthClass: 'w-28',
    variant: 'mint',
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
  <div class="flex items-center justify-center">
    <div class="flex-shrink-0">
      <svg
        :class="[
          'w-5 h-5',
          variant === 'blue' ? 'animate-heartbeat-pulse-blue' : 'animate-heartbeat-pulse',
        ]"
        fill="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"
        />
      </svg>
    </div>

    <div
      :class="[
        'text-base font-semibold text-center',
        variant === 'blue' ? 'typewriter-glow-blue' : 'typewriter-glow',
        props.widthClass,
      ]"
    >
      <TypewriterText :words="quirkWords" :duration="props.duration" />
    </div>
  </div>
</template>

<style scoped>
@keyframes heartbeat-pulse {
  0% {
    transform: scale(1);
    color: var(--text-secondary);
  }
  5% {
    transform: scale(1.25);
    color: var(--surface-cta);
  }
  10% {
    transform: scale(1);
    color: var(--text-secondary);
  }
  15% {
    transform: scale(1.25);
    color: var(--surface-cta);
  }
  20% {
    transform: scale(1);
    color: var(--text-tertiary);
  }
  30% {
    transform: scale(1);
    color: var(--text-secondary);
  }
  35% {
    transform: scale(1.25);
    color: var(--surface-cta);
  }
  40% {
    transform: scale(1);
    color: var(--text-secondary);
  }
  45% {
    transform: scale(1.25);
    color: var(--surface-cta);
  }
  50% {
    transform: scale(1);
    color: var(--text-tertiary);
  }
  60% {
    transform: scale(1);
    color: var(--text-secondary);
  }
  65% {
    transform: scale(1.25);
    color: var(--surface-cta);
  }
  70% {
    transform: scale(1);
    color: var(--text-secondary);
  }
  75% {
    transform: scale(1.25);
    color: var(--surface-cta);
  }
  80% {
    transform: scale(1);
    color: var(--text-tertiary);
  }
  90% {
    transform: scale(1);
    color: var(--text-secondary);
  }
  95% {
    transform: scale(1.25);
    color: var(--surface-cta);
  }
  100% {
    transform: scale(1);
    color: var(--text-secondary);
  }
}

.animate-heartbeat-pulse {
  animation: heartbeat-pulse 5.5s ease-in-out infinite;
}

@keyframes text-glow-dim {
  0%,
  100% {
    opacity: 0.7;
    text-shadow: none;
  }
  50% {
    opacity: 1;
    text-shadow:
      0 0 8px color-mix(in srgb, var(--surface-cta) 35%, transparent),
      0 0 16px color-mix(in srgb, var(--surface-cta) 16%, transparent);
  }
}

.typewriter-glow {
  animation: text-glow-dim 2s ease-in-out infinite;
  color: var(--text-primary);
}

/* Blue variant animations */
@keyframes heartbeat-pulse-blue {
  0% {
    transform: scale(1);
    color: var(--color-info-500);
  }
  5% {
    transform: scale(1.25);
    color: var(--color-info-300);
  }
  10% {
    transform: scale(1);
    color: var(--color-info-500);
  }
  15% {
    transform: scale(1.25);
    color: var(--color-info-300);
  }
  20% {
    transform: scale(1);
    color: var(--color-info-700);
  }
  30% {
    transform: scale(1);
    color: var(--color-info-500);
  }
  35% {
    transform: scale(1.25);
    color: var(--color-info-300);
  }
  40% {
    transform: scale(1);
    color: var(--color-info-500);
  }
  45% {
    transform: scale(1.25);
    color: var(--color-info-300);
  }
  50% {
    transform: scale(1);
    color: var(--color-info-700);
  }
  60% {
    transform: scale(1);
    color: var(--color-info-500);
  }
  65% {
    transform: scale(1.25);
    color: var(--color-info-300);
  }
  70% {
    transform: scale(1);
    color: var(--color-info-500);
  }
  75% {
    transform: scale(1.25);
    color: var(--color-info-300);
  }
  80% {
    transform: scale(1);
    color: var(--color-info-700);
  }
  90% {
    transform: scale(1);
    color: var(--color-info-500);
  }
  95% {
    transform: scale(1.25);
    color: var(--color-info-300);
  }
  100% {
    transform: scale(1);
    color: var(--color-info-500);
  }
}

.animate-heartbeat-pulse-blue {
  animation: heartbeat-pulse-blue 5.5s ease-in-out infinite;
}

@keyframes text-glow-dim-blue {
  0%,
  100% {
    opacity: 0.7;
    text-shadow: none;
  }
  50% {
    opacity: 1;
    text-shadow:
      0 0 8px color-mix(in srgb, var(--color-info-500) 35%, transparent),
      0 0 16px color-mix(in srgb, var(--color-info-500) 16%, transparent);
  }
}

.typewriter-glow-blue {
  animation: text-glow-dim-blue 2s ease-in-out infinite;
  color: var(--color-info-300);
}
</style>
