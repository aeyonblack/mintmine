<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink } from 'vue-router'
import { ArrowRight, Star, Zap, MessageCircle } from 'lucide-vue-next'

// Mock data for background carousel cards
const marketSignals = [
  {
    id: 1,
    source: 'reddit',
    text: 'Why is there no simple invoicing tool for freelancers?',
    author: 'u/freelance_dev',
    upvotes: 342,
  },
  {
    id: 2,
    source: 'twitter',
    text: "I'd pay $50/mo just to have a decent Notion offline mode.",
    author: '@indiehacker',
    upvotes: 1205,
  },
  {
    id: 3,
    source: 'g2',
    text: 'Great product but the pricing is impossible for small teams.',
    author: 'Agency Owner',
    upvotes: 89,
  },
  {
    id: 4,
    source: 'hackernews',
    text: 'Show HN: I built a tool to scrape Airbnb prices.',
    author: 'maker_123',
    upvotes: 567,
  },
  {
    id: 5,
    source: 'producthunt',
    text: 'Is there an alternative to Salesforce for startups?',
    author: '@founder_daily',
    upvotes: 234,
  },
  {
    id: 6,
    source: 'reddit',
    text: 'The UX on the current market leader is terrible.',
    author: 'u/ux_design',
    upvotes: 445,
  },
  {
    id: 7,
    source: 'twitter',
    text: 'Wish I could sync my calendar with my todo list better.',
    author: '@productivity_guru',
    upvotes: 890,
  },
  {
    id: 8,
    source: 'reddit',
    text: "Looking for a CRM that doesn't suck.",
    author: 'u/sales_pro',
    upvotes: 123,
  },
  // Duplicate for seamless loop
  {
    id: 1,
    source: 'reddit',
    text: 'Why is there no simple invoicing tool for freelancers?',
    author: 'u/freelance_dev',
    upvotes: 342,
  },
  {
    id: 2,
    source: 'twitter',
    text: "I'd pay $50/mo just to have a decent Notion offline mode.",
    author: '@indiehacker',
    upvotes: 1205,
  },
  {
    id: 3,
    source: 'g2',
    text: 'Great product but the pricing is impossible for small teams.',
    author: 'Agency Owner',
    upvotes: 89,
  },
  {
    id: 4,
    source: 'hackernews',
    text: 'Show HN: I built a tool to scrape Airbnb prices.',
    author: 'maker_123',
    upvotes: 567,
  },
  {
    id: 5,
    source: 'producthunt',
    text: 'Is there an alternative to Salesforce for startups?',
    author: '@founder_daily',
    upvotes: 234,
  },
]

const email = ref('')

const handleJoin = () => {
  // TODO: Implement waitlist logic
  console.log('Joined with:', email.value)
}
</script>

<template>
  <div
    class="min-h-screen bg-[#0F0720] font-sans overflow-hidden text-white selection:bg-yellow-400 selection:text-black"
  >
    <!-- Navbar (Variant) -->
    <nav
      class="absolute top-0 w-full z-50 px-6 py-6 flex items-center justify-between max-w-7xl mx-auto left-0 right-0"
    >
      <div class="flex items-center gap-2">
        <div class="w-8 h-8 rounded-lg bg-yellow-400 flex items-center justify-center">
          <Zap class="text-black fill-black" :size="20" />
        </div>
        <span class="font-bold text-xl tracking-tight">MintMine</span>
      </div>
      <div class="hidden sm:flex items-center gap-6">
        <a
          href="#how"
          class="text-indigo-200 hover:text-white transition-colors text-sm font-medium"
          >How it works</a
        >
        <a
          href="#pricing"
          class="text-indigo-200 hover:text-white transition-colors text-sm font-medium"
          >Pricing</a
        >
        <RouterLink
          to="/login"
          class="text-white hover:text-yellow-300 transition-colors text-sm font-medium"
          >Login</RouterLink
        >
      </div>
    </nav>

    <!-- Moving Background Carousel -->
    <div
      class="absolute inset-0 z-0 overflow-hidden opacity-30 pointer-events-none select-none mask-image-gradient"
    >
      <!-- Row 1 -->
      <div class="flex gap-6 animate-marquee whitespace-nowrap py-6">
        <div
          v-for="(signal, i) in marketSignals"
          :key="`r1-${i}`"
          class="inline-block w-[300px] h-[160px] bg-indigo-900/40 backdrop-blur-md rounded-2xl border border-indigo-700/50 p-5 flex-shrink-0 transform rotate-[-2deg]"
        >
          <div class="flex items-center gap-3 mb-3">
            <div class="w-8 h-8 rounded-full bg-indigo-800 flex items-center justify-center">
              <MessageCircle :size="14" class="text-indigo-300" />
            </div>
            <div>
              <div class="text-xs font-bold text-indigo-200">{{ signal.author }}</div>
              <div class="text-[10px] text-indigo-400 uppercase tracking-wider">
                {{ signal.source }}
              </div>
            </div>
          </div>
          <p
            class="text-indigo-100 text-sm font-medium leading-relaxed whitespace-normal line-clamp-3"
          >
            "{{ signal.text }}"
          </p>
        </div>
      </div>

      <!-- Row 2 (Reverse) -->
      <div class="flex gap-6 animate-marquee-reverse whitespace-nowrap py-6">
        <div
          v-for="(signal, i) in marketSignals"
          :key="`r2-${i}`"
          class="inline-block w-[300px] h-[160px] bg-indigo-900/40 backdrop-blur-md rounded-2xl border border-indigo-700/50 p-5 flex-shrink-0 transform rotate-[2deg]"
        >
          <div class="flex items-center gap-3 mb-3">
            <div class="w-8 h-8 rounded-full bg-violet-800 flex items-center justify-center">
              <Star :size="14" class="text-yellow-400" />
            </div>
            <div>
              <div class="text-xs font-bold text-indigo-200">{{ signal.author }}</div>
              <div class="text-[10px] text-indigo-400 uppercase tracking-wider">
                {{ signal.source }}
              </div>
            </div>
          </div>
          <p
            class="text-indigo-100 text-sm font-medium leading-relaxed whitespace-normal line-clamp-3"
          >
            "{{ signal.text }}"
          </p>
        </div>
      </div>
    </div>

    <!-- Gradient Overlay to fade background -->
    <div
      class="absolute inset-0 bg-linear-to-b from-[#0F0720]/90 via-[#0F0720]/70 to-[#0F0720] z-0"
    ></div>
    <div
      class="absolute inset-0 bg-[radial-gradient(ellipse_at_top,var(--tw-gradient-stops))] from-violet-900/40 via-[#0F0720]/0 to-transparent z-0"
    ></div>

    <!-- Main Hero Content -->
    <div
      class="relative z-10 flex flex-col items-center justify-center min-h-screen px-4 text-center pt-20"
    >
      <!-- Pill Badge -->
      <div
        class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-violet-900/50 border border-violet-700/50 text-yellow-300 text-xs font-bold uppercase tracking-widest mb-8 hover:bg-violet-800/50 transition-colors cursor-default shadow-[0_0_20px_-5px_rgba(167,139,250,0.3)]"
      >
        <SparklesIcon class="w-3 h-3" />
        <span>New: Reddit Deep-Dive v2.0</span>
      </div>

      <!-- Headline -->
      <h1 class="text-5xl sm:text-7xl md:text-8xl font-black tracking-tighter mb-8 leading-[0.9]">
        <span class="block text-white mb-2">Build What</span>
        <span
          class="text-transparent bg-clip-text bg-linear-to-r from-yellow-300 via-yellow-400 to-orange-400 drop-shadow-sm"
          >People Buy.</span
        >
      </h1>

      <!-- Subheadline -->
      <p
        class="text-lg sm:text-2xl text-indigo-200 mb-10 max-w-2xl mx-auto leading-relaxed font-light"
      >
        Stop guessing. We analyze millions of online conversations to find
        <strong class="text-white font-semibold">painful problems</strong> users are already trying
        to pay for.
      </p>

      <!-- CTA Section -->
      <div class="flex flex-col sm:flex-row items-center gap-4 w-full max-w-md mx-auto">
        <input
          v-model="email"
          type="email"
          placeholder="Enter your email..."
          class="w-full bg-white/5 border border-indigo-500/30 rounded-xl px-5 py-4 text-white placeholder:text-indigo-400 focus:border-yellow-400 focus:ring-1 focus:ring-yellow-400 transition-all outline-none"
        />
        <button
          @click="handleJoin"
          class="w-full sm:w-auto px-8 py-4 bg-yellow-400 hover:bg-yellow-300 text-black font-black text-lg rounded-xl transition-all transform hover:scale-105 hover:shadow-[0_0_30px_-5px_rgba(250,204,21,0.5)] flex items-center justify-center gap-2 whitespace-nowrap"
        >
          Get Access
          <ArrowRight class="w-5 h-5 stroke-3" />
        </button>
      </div>

      <!-- Social Proof / Stats -->
      <div class="mt-16 flex flex-wrap justify-center gap-8 sm:gap-16 opacity-80">
        <div class="flex flex-col items-center gap-1">
          <div class="text-3xl font-black text-white">50M+</div>
          <div class="text-xs font-bold text-indigo-400 uppercase tracking-widest">
            Discussions Scanned
          </div>
        </div>
        <div class="flex flex-col items-center gap-1">
          <div class="text-3xl font-black text-white">12k+</div>
          <div class="text-xs font-bold text-indigo-400 uppercase tracking-widest">
            Opportunities Found
          </div>
        </div>
        <div class="flex flex-col items-center gap-1">
          <div class="text-3xl font-black text-white">Zero</div>
          <div class="text-xs font-bold text-indigo-400 uppercase tracking-widest">Guesswork</div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Smooth fade for the background carousel edges */
.mask-image-gradient {
  mask-image: linear-gradient(to bottom, transparent, black 20%, black 80%, transparent);
  -webkit-mask-image: linear-gradient(to bottom, transparent, black 20%, black 80%, transparent);
}
</style>
