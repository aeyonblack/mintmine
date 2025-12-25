<script setup lang="ts">
import { Terminal, Cpu, Filter } from 'lucide-vue-next'
import FeatureCard from './FeatureCard.vue'

const features = [
  {
    icon: Terminal,
    title: 'Python "Trash Filter"',
    description: 'We process comments locally using ',
    highlight: 'all-MiniLM-L6-v2',
    suffix: ' to discard 90% of spam before it ever hits your dashboard.',
  },
  {
    icon: Cpu,
    title: 'Semantic Clustering',
    description:
      "We don't show you word clouds. We group data into actionable tickets: \"Missing Feature\", \"Bug\", or \"Pricing Complaint\".",
    highlight: null,
    suffix: '',
  },
  {
    icon: Filter,
    title: 'High Signal, Low Noise',
    description:
      'Filtered for Builders. We ignore "Great post!" comments and only surface the engineering problems you can solve.',
    highlight: null,
    suffix: '',
  },
]
</script>

<template>
  <section class="px-4 sm:px-6 lg:px-8 py-20 sm:py-28 border-t border-strata-800">
    <div class="max-w-7xl mx-auto">
      <!-- Section Header -->
      <div class="text-center mb-12 sm:mb-16">
        <h2 class="text-2xl sm:text-3xl md:text-4xl font-bold text-white mb-4">
          How It Works
        </h2>
        <p class="text-slate-400 text-lg max-w-2xl mx-auto">
          Powered by local AI models and smart filtering to give you signal, not noise.
        </p>
      </div>

      <!-- Features Grid -->
      <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-6 sm:gap-8">
        <FeatureCard
          v-for="(feature, index) in features"
          :key="index"
          :icon="feature.icon"
          :title="feature.title"
          :description="''"
        >
          {{ feature.description }}
          <span v-if="feature.highlight" class="text-mint font-mono text-xs sm:text-sm">
            {{ feature.highlight }}
          </span>
          {{ feature.suffix }}
        </FeatureCard>
      </div>
    </div>
  </section>
</template>
