<script setup lang="ts">
import { Pickaxe, Sparkles, Target, Trash2, Brain, Crosshair } from 'lucide-vue-next'
import FeatureCard from './FeatureCard.vue'
</script>

<template>
  <section class="relative px-4 sm:px-6 lg:px-8 py-20 sm:py-28 border-t border-strata-800 overflow-hidden">
    <!-- Subtle background accent -->
    <div class="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-mint/5 rounded-full blur-[120px] pointer-events-none"></div>

    <div class="relative max-w-7xl mx-auto">
      <!-- Section Header -->
      <div class="text-center mb-14 sm:mb-20">
        <!-- Badge -->
        <div class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-strata-800/80 border border-strata-700 text-xs font-medium text-mint mb-6">
          <Pickaxe :size="12" />
          <span>The Mining Process</span>
        </div>

        <h2 class="text-3xl sm:text-4xl md:text-5xl font-black text-white mb-5 tracking-tight">
          From Raw Data to
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-mint to-mint-glow">
            Golden Insights
          </span>
        </h2>
        <p class="text-slate-400 text-lg sm:text-xl max-w-2xl mx-auto leading-relaxed">
          We do the dirty work. Scrape thousands of comments, filter out the garbage,
          and serve you only the <span class="text-white font-medium">actionable opportunities</span> that matter.
        </p>
      </div>

      <!-- Features Grid -->
      <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-6 sm:gap-8">
        <!-- Feature 1: Scrape -->
        <FeatureCard
          :icon="Target"
          title="Mine Every Source"
          :step="1"
          accent-color="mint"
        >
          Reddit threads, GitHub issues, App Store reviews, YouTube comments—we dig through it all.
          <span class="text-mint font-medium">No stone left unturned.</span>
        </FeatureCard>

        <!-- Feature 2: Filter -->
        <FeatureCard
          :icon="Trash2"
          title="Trash Filter™"
          :step="2"
          accent-color="pain"
        >
          Our local AI model (<span class="text-mint font-mono text-sm">all-MiniLM-L6-v2</span>) kills
          <span class="text-pain font-medium">90% of spam</span> before you ever see it. No "Great post!" noise.
        </FeatureCard>

        <!-- Feature 3: Cluster -->
        <FeatureCard
          :icon="Brain"
          title="Smart Clustering"
          :step="3"
          accent-color="gold"
        >
          Forget word clouds. We group complaints into <span class="text-gold font-medium">actionable buckets</span>:
          Missing Features, Pricing Pain, UX Bugs. Ready for your roadmap.
        </FeatureCard>
      </div>

      <!-- Bottom CTA / Additional info -->
      <div class="mt-14 sm:mt-20 text-center">
        <div class="inline-flex flex-wrap items-center justify-center gap-x-8 gap-y-4 text-sm text-slate-500">
          <div class="flex items-center gap-2">
            <Sparkles :size="16" class="text-mint" />
            <span>Updated in real-time</span>
          </div>
          <div class="flex items-center gap-2">
            <Crosshair :size="16" class="text-mint" />
            <span>98% relevance accuracy</span>
          </div>
          <div class="flex items-center gap-2">
            <Brain :size="16" class="text-mint" />
            <span>100% local processing</span>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
