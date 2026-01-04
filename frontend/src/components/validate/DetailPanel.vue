<script setup lang="ts">
import { ref, computed } from 'vue'
import { X, Lightbulb, Archive, ExternalLink, MessageSquare, ChevronDown, ChevronUp, ArrowUpRight } from 'lucide-vue-next'
import BrandIcons from './BrandIcons.vue'
import type { KanbanCard, Intensity } from '@/types/validate'

const props = defineProps<{
  card: KanbanCard
}>()

const emit = defineEmits<{
  close: []
}>()

const showAllMentions = ref(false)
const INITIAL_MENTIONS_COUNT = 3

const intensityColors: Record<Intensity, string> = {
  'Critical': 'bg-red-500/20 text-red-400 border-red-500/30',
  'High': 'bg-amber-500/20 text-amber-400 border-amber-500/30',
  'Medium': 'bg-blue-500/20 text-blue-400 border-blue-500/30',
  'Low': 'bg-slate-500/20 text-slate-400 border-slate-500/30',
}

const visibleComments = computed(() => {
  if (showAllMentions.value) {
    return props.card.comments
  }
  return props.card.comments.slice(0, INITIAL_MENTIONS_COUNT)
})

const hasMoreComments = computed(() => props.card.comments.length > INITIAL_MENTIONS_COUNT)

// Generate AI insight based on card
const aiInsight = computed(() => {
  const { count, sources, intensity, title } = props.card

  if (intensity === 'Critical') {
    return `This is a critical issue mentioned ${count} times across ${sources.length} platforms. Users are actively churning or refusing to adopt due to this problem. Addressing "${title}" should be a top priority and could be a key differentiator.`
  }
  if (intensity === 'High') {
    return `With ${count} mentions, this represents a significant opportunity. Users are vocal about this pain point. Building a solution that addresses "${title}" could capture frustrated users from competitors.`
  }
  return `This issue has moderate demand with ${count} mentions. Consider adding this to your roadmap as a future enhancement to improve user satisfaction.`
})

// Get source URL based on source type
const getSourceUrl = (source: string): string => {
  const urls: Record<string, string> = {
    reddit: 'https://reddit.com/search?q=',
    github: 'https://github.com/search?q=',
    hackernews: 'https://hn.algolia.com/?q=',
    producthunt: 'https://www.producthunt.com/search?q=',
    appstore: 'https://apps.apple.com/search?term=',
    playstore: 'https://play.google.com/store/search?q=',
    youtube: 'https://www.youtube.com/results?search_query=',
    chrome: 'https://chrome.google.com/webstore/search/',
  }
  return urls[source] || '#'
}
</script>

<template>
  <!-- Backdrop -->
  <Teleport to="body">
    <div class="fixed inset-0 z-50 flex justify-end">
      <div
        class="absolute inset-0 bg-strata-950/60 backdrop-blur-sm animate-fade-in"
        @click="emit('close')"
      ></div>

      <!-- Panel -->
      <div class="relative w-full max-w-md bg-strata-900 border-l border-strata-700 h-full overflow-hidden flex flex-col animate-slide-in-right">
        <!-- Header -->
        <div class="sticky top-0 bg-strata-900 border-b border-strata-700 p-4 flex items-center justify-between z-10">
          <h2 class="text-lg font-bold text-white">Issue Details</h2>
          <button
            @click="emit('close')"
            class="w-8 h-8 rounded-lg bg-strata-800 hover:bg-strata-700 flex items-center justify-center text-slate-400 hover:text-white transition-colors"
          >
            <X :size="18" />
          </button>
        </div>

        <!-- Content -->
        <div class="flex-1 overflow-y-auto p-4 space-y-6">
          <!-- Title & Intensity -->
          <div>
            <div class="flex items-center gap-3 mb-3">
              <span
                class="px-2.5 py-1 text-xs font-semibold rounded-lg border"
                :class="intensityColors[card.intensity]"
              >
                {{ card.intensity }}
              </span>
              <span class="text-sm text-slate-500 flex items-center gap-1">
                <MessageSquare :size="12" />
                {{ card.count }} mentions
              </span>
            </div>
            <h3 class="text-xl font-bold text-white">{{ card.title }}</h3>
          </div>

          <!-- Sources with Visit Links -->
          <div>
            <label class="text-xs text-slate-500 uppercase tracking-wider mb-2 block">Found In</label>
            <div class="flex flex-wrap gap-2">
              <a
                v-for="source in card.sources"
                :key="source"
                :href="getSourceUrl(source)"
                target="_blank"
                rel="noopener noreferrer"
                class="flex items-center gap-2 px-3 py-1.5 bg-strata-800 rounded-lg border border-strata-700 hover:border-mint/30 transition-colors group"
              >
                <BrandIcons :name="source as any" :size="14" />
                <span class="text-sm text-slate-300 capitalize">{{ source }}</span>
                <ExternalLink :size="10" class="text-slate-500 group-hover:text-mint transition-colors" />
              </a>
            </div>
          </div>

          <!-- Summary -->
          <div>
            <label class="text-xs text-slate-500 uppercase tracking-wider mb-2 block">Summary</label>
            <p class="text-slate-300 leading-relaxed">{{ card.summary }}</p>
          </div>

          <!-- AI Insight -->
          <div class="bg-mint/10 border border-mint/20 rounded-xl p-4">
            <div class="flex items-center gap-2 mb-2">
              <Lightbulb :size="16" class="text-mint" />
              <span class="text-sm font-semibold text-mint">AI Insight</span>
            </div>
            <p class="text-sm text-slate-300 leading-relaxed">{{ aiInsight }}</p>
          </div>

          <!-- Evidence / Comments -->
          <div>
            <div class="flex items-center justify-between mb-3">
              <label class="text-xs text-slate-500 uppercase tracking-wider">
                Evidence
                <span class="text-slate-600 ml-1">({{ card.comments.length }} mentions)</span>
              </label>
            </div>

            <div class="space-y-3">
              <div
                v-for="(comment, index) in visibleComments"
                :key="index"
                class="p-4 bg-strata-800/50 rounded-xl border border-strata-700 hover:border-strata-600 transition-all animate-fade-in-up"
                :style="{ animationDelay: `${index * 50}ms` }"
              >
                <div class="flex items-center justify-between mb-2">
                  <div class="flex items-center gap-2">
                    <BrandIcons :name="comment.source as any" :size="12" />
                    <span class="text-xs font-medium text-slate-300">{{ comment.author }}</span>
                    <span class="text-xs text-slate-500">{{ comment.timeAgo }}</span>
                  </div>
                  <div class="flex items-center gap-2">
                    <span v-if="comment.upvotes" class="text-xs text-mint flex items-center gap-1">
                      <ArrowUpRight :size="10" />
                      {{ comment.upvotes }}
                    </span>
                  </div>
                </div>
                <p class="text-sm text-slate-300 italic leading-relaxed mb-2">"{{ comment.text }}"</p>
                <a
                  v-if="comment.url && comment.url !== '#'"
                  :href="comment.url"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="inline-flex items-center gap-1.5 text-xs text-slate-500 hover:text-mint transition-colors"
                >
                  <ExternalLink :size="10" />
                  Visit source
                </a>
              </div>
            </div>

            <!-- Show More/Less Button -->
            <button
              v-if="hasMoreComments"
              @click="showAllMentions = !showAllMentions"
              class="w-full mt-3 py-2 text-sm text-slate-400 hover:text-mint flex items-center justify-center gap-2 transition-colors"
            >
              <template v-if="showAllMentions">
                <ChevronUp :size="16" />
                Show less
              </template>
              <template v-else>
                <ChevronDown :size="16" />
                Show all {{ card.comments.length }} mentions
              </template>
            </button>
          </div>
        </div>

        <!-- Action Buttons -->
        <div class="sticky bottom-0 bg-strata-900 border-t border-strata-700 p-4 flex gap-3">
          <button
            class="flex-1 px-4 py-3 bg-strata-800 hover:bg-strata-700 border border-strata-700 rounded-xl text-slate-300 hover:text-white transition-all flex items-center justify-center gap-2"
          >
            <Archive :size="18" />
            Archive
          </button>
          <button
            class="flex-1 px-4 py-3 bg-strata-800 hover:bg-strata-700 border border-strata-700 rounded-xl text-slate-300 hover:text-white transition-all flex items-center justify-center gap-2"
          >
            <BrandIcons name="github" :size="18" />
            Create Issue
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.animate-slide-in-right {
  animation: slideInRight 0.3s ease-out;
}

.animate-fade-in {
  animation: fadeIn 0.2s ease-out;
}

.animate-fade-in-up {
  animation: fadeInUp 0.3s ease-out both;
}

@keyframes slideInRight {
  from {
    opacity: 0;
    transform: translateX(100%);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
