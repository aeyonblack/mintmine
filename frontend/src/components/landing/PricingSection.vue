<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Check, Sparkles, Zap, Crown, ArrowRight } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { buildLoginWithNext, buildUpgradePath } from '@/utils/billingAccess'

const router = useRouter()
const authStore = useAuthStore()

const tiers = [
  {
    slug: 'builder',
    name: 'Builder',
    description: 'For solo founders validating demand every week.',
    monthlyPrice: 39,
    icon: Zap,
    iconBg: 'bg-mint/10',
    iconColor: 'text-mint',
    cta: 'Start Builder',
    ctaStyle: 'bg-mint hover:bg-mint-glow text-strata-950',
    popular: true,
    cardGradient: 'bg-gradient-to-b from-mint/10 to-strata-900 border-2 border-mint/30 shadow-2xl shadow-mint/10',
    badgeStyle: 'bg-mint text-strata-950',
    checkBg: 'bg-mint/20',
    checkColor: 'text-mint',
    features: [
      'Reddit, Hacker News, and Product Hunt search',
      'Keyword and conversation search modes',
      '100 search requests per month',
      '5 active alerts',
      '60 alert runs per month',
      '30 days of retained history',
      'Up to 100 results per source',
      'Email alert delivery at launch',
    ],
  },
  {
    slug: 'pro',
    name: 'Pro',
    description: 'For operators who need more room and realtime delivery.',
    monthlyPrice: 79,
    icon: Crown,
    iconBg: 'bg-gold/10',
    iconColor: 'text-gold',
    cta: 'Go Pro',
    ctaStyle: 'bg-strata-800 hover:bg-strata-700 text-white border border-strata-700',
    popular: false,
    checkBg: 'bg-gold/15',
    checkColor: 'text-gold',
    features: [
      'Everything in Builder',
      '1,000 search requests per month',
      '10 active alerts',
      '240 alert runs per month',
      '90 days of retained history',
      'Realtime alerts enabled',
      'More room to monitor the same three sources',
      'Portal-managed subscription changes and billing history',
    ],
  },
] as const

async function handlePlanClick(planSlug: (typeof tiers)[number]['slug']) {
  if (!authStore.isReady) {
    await authStore.initialize()
  }

  const upgradePath = buildUpgradePath({
    plan: planSlug,
  })
  if (authStore.isAuthenticated) {
    await router.push(upgradePath)
    return
  }

  await router.push(buildLoginWithNext(upgradePath))
}

onMounted(() => {
  if (!authStore.isReady) {
    void authStore.initialize()
  }
})
</script>

<template>
  <section id="pricing" class="relative px-4 sm:px-6 lg:px-8 py-20 sm:py-28 overflow-hidden">
    <div
      class="absolute inset-0 bg-gradient-to-b from-strata-950 via-strata-900/50 to-strata-950"
    ></div>
    <div
      class="absolute inset-0 opacity-[0.03]"
      style="
        background-image: linear-gradient(#A3E635 1px, transparent 1px),
          linear-gradient(90deg, #A3E635 1px, transparent 1px);
        background-size: 60px 60px;
      "
    ></div>

    <div class="relative max-w-5xl mx-auto">
      <div class="text-center mb-12 sm:mb-16">
        <div
          class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-strata-800/80 border border-strata-700 text-xs font-medium text-mint mb-6"
        >
          <Sparkles :size="12" />
          <span>Live Plans</span>
        </div>

        <h2 class="text-4xl sm:text-5xl md:text-6xl font-black text-white mb-5 tracking-tight">
          Two Plans.
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-mint to-mint-glow">
            No Pricing Theater.
          </span>
        </h2>
        <p class="text-slate-400 text-lg sm:text-xl max-w-2xl mx-auto leading-relaxed">
          Builder gets you into the workflow fast. Pro gives you more room for ongoing search and alerts.
        </p>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 lg:gap-8 max-w-5xl mx-auto">
        <div v-for="tier in tiers" :key="tier.slug" class="relative group">
          <div v-if="tier.popular" class="absolute -top-4 left-1/2 -translate-x-1/2 z-10">
            <span
              class="px-4 py-1.5 rounded-full text-xs font-bold uppercase tracking-wider"
              :class="tier.badgeStyle"
            >
              Recommended
            </span>
          </div>

          <div
            class="h-full rounded-2xl p-6 sm:p-8 transition-all duration-300"
            :class="
              tier.popular
                ? tier.cardGradient
                : 'bg-strata-900/80 border border-strata-700/50 hover:border-strata-600'
            "
          >
            <div class="flex items-center gap-3 mb-4">
              <div class="w-10 h-10 rounded-xl flex items-center justify-center" :class="tier.iconBg">
                <component :is="tier.icon" :size="20" :class="tier.iconColor" />
              </div>
              <div>
                <h3 class="text-xl font-bold text-white">{{ tier.name }}</h3>
                <p class="text-slate-500 text-sm">{{ tier.description }}</p>
              </div>
            </div>

            <div class="mb-6">
              <div class="flex items-baseline gap-1">
                <span class="text-5xl font-black text-white">${{ tier.monthlyPrice }}</span>
                <span class="text-slate-500 text-sm">/month</span>
              </div>
              <p class="text-slate-500 text-xs mt-1">Billed monthly</p>
            </div>

            <button
              type="button"
              class="w-full py-3 px-4 rounded-xl font-bold text-sm transition-all duration-200 flex items-center justify-center gap-2 group/btn mb-8"
              :class="tier.ctaStyle"
              @click="handlePlanClick(tier.slug)"
            >
              {{ tier.cta }}
              <ArrowRight :size="16" class="group-hover/btn:translate-x-0.5 transition-transform" />
            </button>

            <ul class="space-y-3">
              <li v-for="feature in tier.features" :key="feature" class="flex items-center gap-3">
                <div
                  class="w-5 h-5 rounded-full flex items-center justify-center flex-shrink-0"
                  :class="tier.checkBg"
                >
                  <Check :size="12" :class="tier.checkColor" />
                </div>
                <span class="text-sm text-slate-300">
                  {{ feature }}
                </span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
