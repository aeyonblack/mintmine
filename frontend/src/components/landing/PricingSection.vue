<script setup lang="ts">
import { ref } from 'vue'
import { Check, X, Sparkles, Zap, Crown, ArrowRight } from 'lucide-vue-next'

const isAnnual = ref(true)

const tiers = [
  {
    name: 'Free',
    description: 'Explore the platform',
    monthlyPrice: 0,
    annualPrice: 0,
    icon: Sparkles,
    iconBg: 'bg-slate-800',
    iconColor: 'text-slate-400',
    cta: 'Get Started',
    ctaStyle: 'bg-strata-800 hover:bg-strata-700 text-white border border-strata-700',
    popular: false,
    features: [
      { text: '1 project', included: true, highlight: false },
      { text: 'Reddit data only', included: true, highlight: false },
      { text: '10 searches / month', included: true, highlight: false },
      { text: '7 days of history', included: true, highlight: false },
      { text: 'Top 5 pain points', included: true, highlight: false },
      { text: 'AI Clustering', included: false, highlight: false },
      { text: 'Export & API', included: false, highlight: false },
      { text: 'Integrations', included: false, highlight: false },
    ],
  },
  {
    name: 'Builder',
    description: 'For solo founders',
    monthlyPrice: 29,
    annualPrice: 290,
    icon: Zap,
    iconBg: 'bg-gold/10',
    iconColor: 'text-gold',
    cta: 'Start Building',
    ctaStyle: 'bg-gold hover:bg-yellow-400 text-strata-950',
    popular: true,
    cardGradient: 'bg-gradient-to-b from-gold/10 to-strata-900 border-2 border-gold/30 shadow-2xl shadow-gold/10',
    badgeStyle: 'bg-gold text-strata-950',
    checkBg: 'bg-gold/20',
    checkColor: 'text-gold',
    features: [
      { text: '5 projects', included: true, highlight: true },
      { text: 'Reddit + GitHub + App Store', included: true, highlight: true },
      { text: 'Unlimited searches', included: true, highlight: false },
      { text: '90 days of history', included: true, highlight: false },
      { text: 'Unlimited pain points', included: true, highlight: false },
      { text: 'AI Clustering', included: true, highlight: true },
      { text: 'CSV Export', included: true, highlight: false },
      { text: 'GitHub & GitLab', included: true, highlight: false },
    ],
  },
  {
    name: 'Pro',
    description: 'For power users',
    monthlyPrice: 79,
    annualPrice: 790,
    icon: Crown,
    iconBg: 'bg-pain/10',
    iconColor: 'text-pain',
    cta: 'Go Pro',
    ctaStyle: 'bg-strata-800 hover:bg-strata-700 text-white border border-strata-700',
    popular: false,
    features: [
      { text: 'Unlimited projects', included: true, highlight: true },
      { text: 'All 6+ data sources', included: true, highlight: true },
      { text: 'Unlimited searches', included: true, highlight: false },
      { text: '12 months of history', included: true, highlight: true },
      { text: 'Unlimited pain points', included: true, highlight: false },
      { text: 'AI Clustering + Trends', included: true, highlight: true },
      { text: 'CSV, JSON & API access', included: true, highlight: false },
      { text: 'All integrations + Slack', included: true, highlight: false },
    ],
  },
]

const scrollToWaitlist = () => {
  const element = document.getElementById('waitlist')
  if (element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }
}
</script>

<template>
  <section id="pricing" class="relative px-4 sm:px-6 lg:px-8 py-20 sm:py-28 overflow-hidden">
    <!-- Background gradient -->
    <div
      class="absolute inset-0 bg-gradient-to-b from-strata-950 via-strata-900/50 to-strata-950"
    ></div>

    <!-- Background grid pattern -->
    <div
      class="absolute inset-0 opacity-[0.03]"
      style="
        background-image: linear-gradient(#00DC82 1px, transparent 1px),
          linear-gradient(90deg, #00DC82 1px, transparent 1px);
        background-size: 60px 60px;
      "
    ></div>

    <div class="relative max-w-6xl mx-auto">
      <!-- Section Header -->
      <div class="text-center mb-12 sm:mb-16">
        <div
          class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-strata-800/80 border border-strata-700 text-xs font-medium text-mint mb-6"
        >
          <Sparkles :size="12" />
          <span>Simple Pricing</span>
        </div>

        <h2 class="text-4xl sm:text-5xl md:text-6xl font-black text-white mb-5 tracking-tight">
          Start Free.
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-mint to-mint-glow">
            Scale as You Grow.
          </span>
        </h2>
        <p class="text-slate-400 text-lg sm:text-xl max-w-2xl mx-auto leading-relaxed">
          No credit card required. Upgrade when you're ready.
        </p>

        <!-- Billing Toggle -->
        <div class="flex items-center justify-center gap-4 mt-8">
          <span
            :class="[
              'text-sm font-medium transition-colors',
              !isAnnual ? 'text-white' : 'text-slate-500',
            ]"
          >
            Monthly
          </span>
          <button
            @click="isAnnual = !isAnnual"
            class="relative w-14 h-7 rounded-full bg-strata-800 border border-strata-700 transition-colors"
            :class="isAnnual ? 'bg-mint/20 border-mint/30' : ''"
          >
            <span
              class="absolute top-1 left-1 w-5 h-5 rounded-full bg-white transition-transform duration-200"
              :class="isAnnual ? 'translate-x-7 bg-mint' : ''"
            ></span>
          </button>
          <span
            :class="[
              'text-sm font-medium transition-colors',
              isAnnual ? 'text-white' : 'text-slate-500',
            ]"
          >
            Annual
          </span>
          <span
            class="text-xs font-bold text-mint bg-mint/10 px-2 py-1 rounded-full transition-opacity duration-200"
            :class="isAnnual ? 'opacity-100' : 'opacity-0'"
          >
            Save 17%
          </span>
        </div>
      </div>

      <!-- Pricing Cards -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6 lg:gap-8">
        <div v-for="tier in tiers" :key="tier.name" class="relative group">
          <!-- Popular Badge -->
          <div v-if="tier.popular" class="absolute -top-4 left-1/2 -translate-x-1/2 z-10">
            <span
              class="px-4 py-1.5 rounded-full text-xs font-bold uppercase tracking-wider"
              :class="tier.badgeStyle || 'bg-mint text-strata-950'"
            >
              Recommended
            </span>
          </div>

          <div
            class="h-full rounded-2xl p-6 sm:p-8 transition-all duration-300"
            :class="[
              tier.popular
                ? tier.cardGradient || 'bg-gradient-to-b from-mint/10 to-strata-900 border-2 border-mint/30 shadow-2xl shadow-mint/10'
                : 'bg-strata-900/80 border border-strata-700/50 hover:border-strata-600',
            ]"
          >
            <!-- Tier Header -->
            <div class="flex items-center gap-3 mb-4">
              <div
                class="w-10 h-10 rounded-xl flex items-center justify-center"
                :class="tier.iconBg"
              >
                <component :is="tier.icon" :size="20" :class="tier.iconColor" />
              </div>
              <div>
                <h3 class="text-xl font-bold text-white">{{ tier.name }}</h3>
                <p class="text-slate-500 text-sm">{{ tier.description }}</p>
              </div>
            </div>

            <!-- Price -->
            <div class="mb-6">
              <div class="flex items-baseline gap-1">
                <span class="text-5xl font-black text-white">
                  ${{ isAnnual ? Math.round(tier.annualPrice / 12) : tier.monthlyPrice }}
                </span>
                <span class="text-slate-500 text-sm">/month</span>
              </div>
              <p class="text-slate-500 text-xs mt-1 h-4">
                <span v-if="tier.annualPrice > 0 && isAnnual">
                  Billed annually (${{ tier.annualPrice }}/year)
                </span>
                <span v-else-if="tier.monthlyPrice === 0"> Free forever </span>
              </p>
            </div>

            <!-- CTA Button -->
            <button
              @click="scrollToWaitlist"
              class="w-full py-3 px-4 rounded-xl font-bold text-sm transition-all duration-200 flex items-center justify-center gap-2 group/btn mb-8"
              :class="tier.ctaStyle"
            >
              {{ tier.cta }}
              <ArrowRight :size="16" class="group-hover/btn:translate-x-0.5 transition-transform" />
            </button>

            <!-- Features List -->
            <ul class="space-y-3">
              <li
                v-for="feature in tier.features"
                :key="feature.text"
                class="flex items-center gap-3"
              >
                <div
                  class="w-5 h-5 rounded-full flex items-center justify-center flex-shrink-0"
                  :class="feature.included ? (tier.checkBg || 'bg-mint/20') : 'bg-strata-800'"
                >
                  <Check v-if="feature.included" :size="12" :class="tier.checkColor || 'text-mint'" />
                  <X v-else :size="12" class="text-slate-600" />
                </div>
                <span
                  :class="[
                    'text-sm',
                    feature.included
                      ? feature.highlight
                        ? 'text-white font-semibold'
                        : 'text-slate-300'
                      : 'text-slate-600',
                  ]"
                >
                  {{ feature.text }}
                </span>
              </li>
            </ul>
          </div>
        </div>
      </div>

      <!-- Bottom CTA -->
      <div class="mt-16 text-center">
        <p class="text-slate-400 mb-6">
          Join the waitlist now and get a
          <span class="text-mint font-semibold">50% discount</span> on any paid plan.
        </p>
        <button
          @click="scrollToWaitlist"
          class="inline-flex items-center gap-2 px-8 py-4 rounded-xl bg-mint hover:bg-mint-glow text-strata-950 font-bold text-lg transition-all shadow-lg shadow-mint/20 hover:shadow-mint/40 hover:scale-[1.02] active:scale-[0.98]"
        >
          Get Early Access
          <ArrowRight :size="20" />
        </button>
      </div>
    </div>
  </section>
</template>
