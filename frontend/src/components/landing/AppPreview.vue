<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import {
  ArrowRight,
  TrendingUp,
  MessageSquare,
  Zap,
  RefreshCw,
  DollarSign,
  Users,
  Target,
} from 'lucide-vue-next'

const isVisible = ref(false)

// Validation scenarios that cycle
const activeScenarioIndex = ref(0)

const scenarios = [
  {
    query: '"need a better invoicing tool"',
    type: 'User Demand',
    typeIcon: Users,
    description: 'Find users actively seeking solutions',
    color: 'mint',
  },
  {
    query: '"Notion missing features"',
    type: 'Feature Gaps',
    typeIcon: Target,
    description: 'Discover unmet needs in competitors',
    color: 'gold',
  },
  {
    query: '"switching from Stripe"',
    type: 'Product-Market Fit',
    typeIcon: DollarSign,
    description: 'Identify users ready to switch',
    color: 'pain',
  },
]

const currentScenario = computed(() => scenarios[activeScenarioIndex.value]!)

// Content for each scenario
const scenarioContent: Record<number, {
  opportunities: { title: string; requests: number; score: number; badge: string; description: string }[]
  signals: { platform: string; sub: string; text: string; engagement: number; trend: number }[]
  friction: { type: string; severity: string; text: string; reports: number }[]
}> = {
  0: {
    // User Demand
    opportunities: [
      { title: 'Automated Invoicing', requests: 67, score: 94, badge: 'HIGH DEMAND', description: '67 indie hackers asked for simpler invoicing in the last 30 days.' },
      { title: 'Recurring Billing', requests: 43, score: 82, badge: 'TRENDING', description: '43 requests across 4 platforms' },
      { title: 'Multi-currency', requests: 28, score: 71, badge: 'GROWING', description: '28 mentions this month' },
    ],
    signals: [
      { platform: 'reddit', sub: 'r/SaaS', text: '"I\'d pay $50/mo for something that just handles invoicing without all the bloat..."', engagement: 127, trend: 23 },
      { platform: 'reddit', sub: 'r/startups', text: '"Looking for an invoicing tool that integrates with Stripe. Any recommendations?"', engagement: 89, trend: 18 },
      { platform: 'hn', sub: 'Hacker News', text: '"Built 3 SaaS products, still can\'t find a decent invoicing solution..."', engagement: 156, trend: 31 },
    ],
    friction: [
      { type: 'PAIN', severity: 'Urgent', text: '"FreshBooks pricing is insane for solo founders, need alternatives"', reports: 42 },
      { type: 'GAP', severity: 'Common', text: '"Why doesn\'t any invoicing tool handle international taxes properly?"', reports: 38 },
    ],
  },
  1: {
    // Feature Gaps
    opportunities: [
      { title: 'Offline Mode', requests: 89, score: 97, badge: 'MOST REQUESTED', description: '89 users frustrated by Notion\'s lack of offline support.' },
      { title: 'API Access', requests: 52, score: 85, badge: 'DEVELOPER NEED', description: '52 developers need better API' },
      { title: 'Self-hosting', requests: 41, score: 78, badge: 'PRIVACY', description: '41 requests for self-hosted option' },
    ],
    signals: [
      { platform: 'reddit', sub: 'r/Notion', text: '"Lost 2 hours of work because I had no wifi. When is offline mode coming?"', engagement: 234, trend: 45 },
      { platform: 'github', sub: 'GitHub Issues', text: '"Feature request: Full offline support with sync #2847"', engagement: 312, trend: 67 },
      { platform: 'reddit', sub: 'r/productivity', text: '"Notion is great but the lack of offline is a dealbreaker for me"', engagement: 178, trend: 29 },
    ],
    friction: [
      { type: 'BLOCKER', severity: 'Critical', text: '"Can\'t use Notion on flights, in subways, or anywhere with bad internet"', reports: 89 },
      { type: 'CHURN', severity: 'High', text: '"Switching to Obsidian because I need my notes to work offline"', reports: 67 },
    ],
  },
  2: {
    // Product-Market Fit
    opportunities: [
      { title: 'Lower Pricing', requests: 156, score: 99, badge: 'TOP OPPORTUNITY', description: '156 users actively looking for cheaper Stripe alternatives.' },
      { title: 'Better Payouts', requests: 78, score: 88, badge: 'PAIN POINT', description: '78 complaints about payout speed' },
      { title: 'Simpler Setup', requests: 45, score: 76, badge: 'FRICTION', description: '45 mentions of complex onboarding' },
    ],
    signals: [
      { platform: 'reddit', sub: 'r/Entrepreneur', text: '"Stripe fees are killing my margins. Already switched my side project to Paddle"', engagement: 289, trend: 52 },
      { platform: 'hn', sub: 'Hacker News', text: '"After 3 years on Stripe, moving to LemonSqueezy. The tax handling alone is worth it"', engagement: 445, trend: 78 },
      { platform: 'github', sub: 'GitHub Disc.', text: '"Looking for Stripe alternatives that handle EU VAT automatically"', engagement: 167, trend: 34 },
    ],
    friction: [
      { type: 'SWITCHING', severity: 'Active', text: '"Just migrated 500 customers from Stripe to Paddle in one weekend"', reports: 156 },
      { type: 'COST', severity: 'Pain', text: '"2.9% + 30¢ adds up fast when you\'re doing $50k MRR"', reports: 134 },
    ],
  },
}

const currentContent = computed(() => scenarioContent[activeScenarioIndex.value]!)
const featuredOpportunity = computed(() => currentContent.value.opportunities[0]!)

// Animated values
const searchText = ref('')
const resultsCount = ref(0)
const opportunityScore = ref(0)

// Animate numbers
const animateNumber = (target: number, setter: (v: number) => void, duration: number = 1500) => {
  const start = 0
  const startTime = performance.now()
  const animate = (currentTime: number) => {
    const elapsed = currentTime - startTime
    const progress = Math.min(elapsed / duration, 1)
    const eased = 1 - Math.pow(1 - progress, 3)
    setter(Math.round(start + (target - start) * eased))
    if (progress < 1) requestAnimationFrame(animate)
  }
  requestAnimationFrame(animate)
}

// Type search text
const typeSearch = (text: string) => {
  searchText.value = ''
  let i = 0
  const interval = setInterval(() => {
    if (i < text.length) {
      searchText.value = text.slice(0, i + 1)
      i++
    } else {
      clearInterval(interval)
    }
  }, 50)
}

let scenarioInterval: ReturnType<typeof setInterval> | null = null

const switchScenario = () => {
  activeScenarioIndex.value = (activeScenarioIndex.value + 1) % scenarios.length
  const scenario = scenarios[activeScenarioIndex.value]!
  typeSearch(scenario.query)

  // Animate numbers for new scenario
  setTimeout(() => {
    const content = scenarioContent[activeScenarioIndex.value]!
    const firstOpp = content.opportunities[0]!
    animateNumber(firstOpp.requests * 12, (v) => resultsCount.value = v, 1500)
    animateNumber(firstOpp.score, (v) => opportunityScore.value = v, 1200)
  }, 500)
}

onMounted(() => {
  setTimeout(() => {
    isVisible.value = true
  }, 100)

  // Initial typing
  typeSearch(scenarios[0]!.query)

  // Initial numbers
  setTimeout(() => {
    animateNumber(804, (v) => resultsCount.value = v, 2000)
    animateNumber(94, (v) => opportunityScore.value = v, 1800)
  }, 800)

  // Cycle scenarios every 6 seconds
  scenarioInterval = setInterval(switchScenario, 6000)
})

onUnmounted(() => {
  if (scenarioInterval) clearInterval(scenarioInterval)
})
</script>

<template>
  <section class="relative px-4 sm:px-6 lg:px-8 pt-8 sm:pt-12 pb-24 sm:pb-40 overflow-hidden">
    <!-- Honeycomb Pattern (same as hero) -->
    <div class="absolute inset-0 opacity-[0.1] pointer-events-none">
      <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <pattern
            id="preview-honeycomb"
            width="56"
            height="48.5"
            patternUnits="userSpaceOnUse"
          >
            <!-- First hexagon -->
            <path
              d="M28 1 L41 9 L41 24 L28 32 L15 24 L15 9 Z"
              fill="none"
              stroke="#A3E635"
              stroke-width="0.5"
            />
            <!-- Second hexagon (offset) -->
            <path
              d="M0 25 L13 33 L13 48 L0 56 L-13 48 L-13 33 Z"
              fill="none"
              stroke="#A3E635"
              stroke-width="0.5"
            />
            <!-- Third hexagon (offset, right side) -->
            <path
              d="M56 25 L69 33 L69 48 L56 56 L43 48 L43 33 Z"
              fill="none"
              stroke="#A3E635"
              stroke-width="0.5"
            />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#preview-honeycomb)" />
      </svg>
    </div>

    <div class="relative max-w-5xl mx-auto">
      <!-- Scenario Indicator Pills -->
      <div class="flex justify-center gap-1.5 mb-4">
        <button
          v-for="(scenario, index) in scenarios"
          :key="index"
          @click="activeScenarioIndex = index; typeSearch(scenario.query)"
          class="px-2.5 py-1 rounded-full text-[11px] font-medium transition-all duration-300 flex items-center gap-1"
          :class="[
            activeScenarioIndex === index
              ? scenario.color === 'mint' ? 'bg-mint/15 text-mint border border-mint/20'
                : scenario.color === 'gold' ? 'bg-gold/15 text-gold border border-gold/20'
                : 'bg-pain/15 text-pain border border-pain/20'
              : 'bg-strata-800/50 text-slate-500 border border-strata-700/50 hover:text-slate-400'
          ]"
        >
          <component :is="scenario.typeIcon" :size="10" />
          <span class="hidden sm:inline">{{ scenario.type }}</span>
        </button>
      </div>

      <!-- Browser Window -->
      <div
        class="relative bg-strata-900 border border-strata-700 rounded-2xl shadow-2xl shadow-black/60 overflow-hidden transform transition-all duration-1000"
        :class="isVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-10'"
      >
        <!-- Title Bar -->
        <div class="relative bg-strata-950/90 border-b border-strata-700 px-3 py-2 flex items-center gap-3">
          <div class="flex gap-1.5">
            <div class="w-2.5 h-2.5 rounded-full bg-red-500/80"></div>
            <div class="w-2.5 h-2.5 rounded-full bg-yellow-500/80"></div>
            <div class="w-2.5 h-2.5 rounded-full bg-green-500/80"></div>
          </div>

          <!-- Search Bar -->
          <div class="flex-1 flex justify-center">
            <div class="inline-flex items-center gap-1.5 px-3 py-1 rounded bg-strata-800 text-[11px] text-slate-400 font-mono border border-strata-700 min-w-[200px] sm:min-w-[280px]">
              <svg class="w-2.5 h-2.5 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <span class="text-mint">{{ searchText }}<span class="cursor-blink">|</span></span>
            </div>
          </div>

          <div class="hidden sm:flex items-center gap-1.5 text-[10px] text-slate-500">
            <RefreshCw :size="10" class="spin-slow" />
            <span class="tabular-nums font-mono">{{ resultsCount }} signals</span>
          </div>
        </div>

        <!-- Content Grid -->
        <div class="grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x divide-strata-700 min-h-[420px] md:min-h-[460px] bg-strata-900/80">

          <!-- Demand Signals Column -->
          <div class="p-4 relative overflow-hidden">
            <div class="flex items-center justify-between mb-3">
              <div class="flex items-center gap-2 font-bold text-xs uppercase tracking-wider"
                :class="currentScenario.color === 'mint' ? 'text-mint' : currentScenario.color === 'gold' ? 'text-gold' : 'text-pain'">
                <div class="w-2 h-2 rounded-full" :class="currentScenario.color === 'mint' ? 'bg-mint' : currentScenario.color === 'gold' ? 'bg-gold' : 'bg-pain'"></div>
                Demand Signals
              </div>
              <span class="text-[10px] text-slate-500 bg-strata-800 px-2 py-0.5 rounded-full tabular-nums">{{ currentContent.signals.length * 47 }}</span>
            </div>

            <div class="space-y-2.5">
              <div
                v-for="(signal, index) in currentContent.signals"
                :key="`${activeScenarioIndex}-${index}`"
                class="bg-strata-800 p-2.5 rounded-lg border border-strata-700"
                :class="index === 0 ? 'opacity-100' : index === 1 ? 'opacity-70' : 'opacity-40'"
              >
                <div class="flex items-start justify-between mb-1.5">
                  <!-- Platform Badge with Icon -->
                  <span class="flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded font-medium"
                    :class="signal.platform === 'reddit' ? 'bg-orange-500/10 text-orange-400' : signal.platform === 'github' ? 'bg-white/10 text-white' : 'bg-orange-600/10 text-orange-300'">
                    <!-- Reddit Icon -->
                    <svg v-if="signal.platform === 'reddit'" class="w-2.5 h-2.5" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M12 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0zm5.01 4.744c.688 0 1.25.561 1.25 1.249a1.25 1.25 0 0 1-2.498.056l-2.597-.547-.8 3.747c1.824.07 3.48.632 4.674 1.488.308-.309.73-.491 1.207-.491.968 0 1.754.786 1.754 1.754 0 .716-.435 1.333-1.01 1.614a3.111 3.111 0 0 1 .042.52c0 2.694-3.13 4.87-7.004 4.87-3.874 0-7.004-2.176-7.004-4.87 0-.183.015-.366.043-.534A1.748 1.748 0 0 1 4.028 12c0-.968.786-1.754 1.754-1.754.463 0 .898.196 1.207.49 1.207-.883 2.878-1.43 4.744-1.487l.885-4.182a.342.342 0 0 1 .14-.197.35.35 0 0 1 .238-.042l2.906.617a1.214 1.214 0 0 1 1.108-.701zM9.25 12C8.561 12 8 12.562 8 13.25c0 .687.561 1.248 1.25 1.248.687 0 1.248-.561 1.248-1.249 0-.688-.561-1.249-1.249-1.249zm5.5 0c-.687 0-1.248.561-1.248 1.25 0 .687.561 1.248 1.249 1.248.688 0 1.249-.561 1.249-1.249 0-.687-.562-1.249-1.25-1.249zm-5.466 3.99a.327.327 0 0 0-.231.094.33.33 0 0 0 0 .463c.842.842 2.484.913 2.961.913.477 0 2.105-.056 2.961-.913a.361.361 0 0 0 .029-.463.33.33 0 0 0-.464 0c-.547.533-1.684.73-2.512.73-.828 0-1.979-.196-2.512-.73a.326.326 0 0 0-.232-.095z"/>
                    </svg>
                    <!-- GitHub Icon -->
                    <svg v-else-if="signal.platform === 'github'" class="w-2.5 h-2.5" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                    </svg>
                    <!-- Hacker News Icon -->
                    <svg v-else class="w-2.5 h-2.5" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M0 0v24h24V0H0zm12.3 12.5l-3.6-6.8h1.7l2.8 5.4 2.7-5.4h1.6l-3.5 6.8v4.8h-1.7v-4.8z"/>
                    </svg>
                    {{ signal.sub }}
                  </span>
                  <div class="flex items-center gap-1 text-slate-500">
                    <MessageSquare :size="9" />
                    <span class="text-[9px] tabular-nums">{{ signal.engagement }}</span>
                  </div>
                </div>
                <p class="text-[11px] text-slate-300 mb-1.5 line-clamp-2 leading-relaxed">{{ signal.text }}</p>
                <div class="flex items-center gap-1.5 text-[9px] text-slate-500">
                  <TrendingUp :size="9" :class="currentScenario.color === 'mint' ? 'text-mint' : currentScenario.color === 'gold' ? 'text-gold' : 'text-pain'" />
                  <span class="tabular-nums">+{{ signal.trend }} similar</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Opportunities Column -->
          <div class="p-4 relative bg-strata-800/30">
            <div class="flex items-center justify-between mb-3">
              <div class="flex items-center gap-2 text-mint font-bold text-xs uppercase tracking-wider">
                <div class="w-2 h-2 rounded-full bg-mint pulse-subtle"></div>
                Opportunities
              </div>
              <Zap :size="12" class="text-mint" />
            </div>

            <!-- Featured Card -->
            <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 relative overflow-hidden mb-2.5">
              <div class="absolute top-0 right-0 bg-mint text-strata-950 text-[9px] font-bold px-2 py-0.5 rounded-bl-lg">
                {{ featuredOpportunity.badge }}
              </div>

              <div class="font-bold text-white mb-1 text-sm">{{ featuredOpportunity.title }}</div>
              <p class="text-[11px] text-slate-400 mb-2 leading-relaxed">{{ featuredOpportunity.description }}</p>

              <div class="flex flex-wrap items-center gap-1 mb-2">
                <span class="flex items-center gap-1 px-1.5 py-0.5 rounded bg-strata-950 border border-strata-700 text-[9px] text-slate-400">
                  <svg class="w-2 h-2 text-orange-400" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M12 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0z"/>
                  </svg>
                  Reddit
                </span>
                <span class="flex items-center gap-1 px-1.5 py-0.5 rounded bg-strata-950 border border-strata-700 text-[9px] text-slate-400">
                  <svg class="w-2 h-2" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                  </svg>
                  GitHub
                </span>
                <span class="flex items-center gap-1 px-1.5 py-0.5 rounded bg-strata-950 border border-strata-700 text-[9px] text-slate-400">
                  <svg class="w-2 h-2 text-orange-300" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M0 0v24h24V0H0zm12.3 12.5l-3.6-6.8h1.7l2.8 5.4 2.7-5.4h1.6l-3.5 6.8v4.8h-1.7v-4.8z"/>
                  </svg>
                  HN
                </span>
              </div>

              <div class="pt-2 border-t border-strata-700 flex justify-between items-center">
                <div class="flex items-center gap-2">
                  <span class="text-xs text-mint font-mono font-bold tabular-nums">Score: {{ opportunityScore }}</span>
                  <div class="h-1.5 w-16 bg-strata-700 rounded-full overflow-hidden">
                    <div class="h-full bg-mint rounded-full transition-all duration-1000 ease-out" :style="{ width: `${opportunityScore}%` }"></div>
                  </div>
                </div>
                <div class="h-6 w-6 bg-mint rounded flex items-center justify-center text-strata-950">
                  <ArrowRight :size="12" />
                </div>
              </div>
            </div>

            <!-- Secondary Cards -->
            <div
              v-for="(opp, index) in currentContent.opportunities.slice(1)"
              :key="`opp-${activeScenarioIndex}-${index}`"
              class="bg-strata-800 p-2.5 rounded-lg border border-strata-700 mb-2 last:mb-0"
              :class="index === 0 ? 'opacity-70' : 'opacity-40'"
            >
              <div class="flex items-center justify-between mb-0.5">
                <span class="text-[9px] text-mint bg-mint/10 px-1.5 py-0.5 rounded font-medium">{{ opp.badge }}</span>
                <span class="text-[10px] text-mint font-mono font-bold tabular-nums">{{ opp.score }}</span>
              </div>
              <div class="font-bold text-xs text-white">{{ opp.title }}</div>
              <p class="text-[10px] text-slate-400">{{ opp.description }}</p>
            </div>
          </div>

          <!-- Pain Points Column -->
          <div class="p-4 relative overflow-hidden">
            <div class="flex items-center justify-between mb-3">
              <div class="flex items-center gap-2 text-pain font-bold text-xs uppercase tracking-wider">
                <div class="w-2 h-2 rounded-full bg-pain"></div>
                Pain Points
              </div>
              <span class="text-[10px] text-slate-500 bg-strata-800 px-2 py-0.5 rounded-full tabular-nums">{{ currentContent.friction.length * 23 }}</span>
            </div>

            <div class="space-y-2.5">
              <div
                v-for="(pain, index) in currentContent.friction"
                :key="`${activeScenarioIndex}-pain-${index}`"
                class="bg-strata-800 p-2.5 rounded-lg border border-strata-700"
                :class="index === 0 ? 'opacity-100' : 'opacity-60'"
              >
                <div class="flex items-start justify-between mb-1.5">
                  <span class="text-[9px] text-pain bg-pain/10 px-1.5 py-0.5 rounded font-medium">{{ pain.type }}</span>
                  <span class="text-[9px] text-pain font-medium">{{ pain.severity }}</span>
                </div>
                <p class="text-[11px] text-slate-300 mb-1.5 line-clamp-2 leading-relaxed">{{ pain.text }}</p>
                <div class="flex items-center gap-1.5 text-[9px] text-slate-500">
                  <TrendingUp :size="9" class="text-pain" />
                  <span class="tabular-nums">{{ pain.reports }} reports</span>
                </div>
              </div>
            </div>

            <!-- Insight Box -->
            <div class="mt-3 p-2.5 rounded-lg bg-strata-950 border border-strata-700">
              <div class="text-[9px] text-slate-500 uppercase tracking-wider mb-0.5">Insight</div>
              <p class="text-[11px] text-slate-300">{{ currentScenario.description }}</p>
            </div>
          </div>
        </div>

        <!-- Bottom Stats Bar -->
        <div class="bg-strata-950/80 border-t border-strata-700 px-4 py-2 flex items-center justify-between text-[10px] text-slate-500">
          <div class="flex items-center gap-4">
            <span class="flex items-center gap-1.5">
              <svg class="w-2.5 h-2.5 text-orange-400" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0z"/>
              </svg>
              <span class="text-slate-400">Reddit</span>
            </span>
            <span class="hidden sm:flex items-center gap-1.5">
              <svg class="w-2.5 h-2.5" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
              </svg>
              <span class="text-slate-400">GitHub</span>
            </span>
            <span class="hidden sm:flex items-center gap-1.5">
              <svg class="w-2.5 h-2.5 text-orange-300" viewBox="0 0 24 24" fill="currentColor">
                <path d="M0 0v24h24V0H0zm12.3 12.5l-3.6-6.8h1.7l2.8 5.4 2.7-5.4h1.6l-3.5 6.8v4.8h-1.7v-4.8z"/>
              </svg>
              <span class="text-slate-400">HN</span>
            </span>
          </div>
          <div class="flex items-center gap-1.5 text-mint text-[10px]">
            <span class="font-medium">Live</span>
            <div class="relative">
              <div class="w-1.5 h-1.5 rounded-full bg-mint"></div>
              <div class="w-1.5 h-1.5 rounded-full bg-mint/50 absolute inset-0 ping-slow"></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.cursor-blink {
  animation: blink 1s step-end infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.spin-slow {
  animation: spin 10s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.pulse-subtle {
  animation: pulse-subtle 3s ease-in-out infinite;
}

@keyframes pulse-subtle {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.ping-slow {
  animation: ping-slow 3s cubic-bezier(0, 0, 0.2, 1) infinite;
}

@keyframes ping-slow {
  0% { transform: scale(1); opacity: 0.4; }
  75%, 100% { transform: scale(2); opacity: 0; }
}
</style>
