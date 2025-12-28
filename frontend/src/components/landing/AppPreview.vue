<script setup lang="ts">
import {
  Search,
  ArrowRight,
  TrendingUp,
  MessageSquare,
  Star,
  AlertCircle,
  Zap,
  BarChart3,
} from 'lucide-vue-next'
</script>

<template>
  <section class="relative px-4 sm:px-6 lg:px-8 pb-20 sm:pb-32 overflow-hidden">
    <!-- Hexagon Honeycomb Pattern -->
    <div class="absolute inset-0 opacity-[0.045] pointer-events-none">
      <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <pattern id="preview-hexagons" width="56" height="100" patternUnits="userSpaceOnUse" patternTransform="scale(0.8)">
            <path
              d="M28 66L0 50L0 16L28 0L56 16L56 50L28 66L28 100"
              fill="none"
              stroke="#00DC82"
              stroke-width="0.5"
            />
            <path
              d="M28 0L28 34L0 50L0 84L28 100L56 84L56 50L28 34"
              fill="none"
              stroke="#00DC82"
              stroke-width="0.5"
            />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#preview-hexagons)" />
      </svg>
    </div>

    <div class="relative max-w-5xl mx-auto animate-fade-up" style="animation-delay: 400ms">
      <!-- Browser Window -->
      <div
        class="relative bg-strata-900 border border-strata-700 rounded-2xl shadow-2xl shadow-black/50 overflow-hidden"
      >
        <!-- Title Bar -->
        <div
          class="bg-strata-950/80 border-b border-strata-700 px-4 py-3 flex items-center gap-4"
        >
          <!-- Window Controls -->
          <div class="flex gap-2">
            <div class="w-3 h-3 rounded-full bg-red-500/80"></div>
            <div class="w-3 h-3 rounded-full bg-yellow-500/80"></div>
            <div class="w-3 h-3 rounded-full bg-green-500/80"></div>
          </div>

          <!-- Search Bar -->
          <div class="flex-1 flex justify-center">
            <div
              class="inline-flex items-center gap-2 px-4 py-1.5 rounded-lg bg-strata-800 text-xs text-slate-400 font-mono border border-strata-700"
            >
              <Search :size="12" />
              <span class="hidden sm:inline">mintmine search:</span>
              <span class="text-mint">"linear alternative"</span>
            </div>
          </div>

          <!-- Stats Badge -->
          <div class="hidden sm:flex items-center gap-2 text-xs text-slate-500">
            <BarChart3 :size="12" />
            <span>847 results</span>
          </div>
        </div>

        <!-- Content Grid -->
        <div
          class="grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x divide-strata-700 min-h-[420px] md:min-h-[480px] bg-strata-900/80 backdrop-blur"
        >
          <!-- Pricing Issues Column -->
          <div class="p-4 relative group overflow-hidden">
            <div
              class="absolute inset-0 bg-gold/5 opacity-0 group-hover:opacity-100 transition-opacity"
            ></div>
            <div
              class="flex items-center justify-between mb-4"
            >
              <div class="flex items-center gap-2 text-gold font-bold text-xs uppercase tracking-wider">
                <div class="w-2 h-2 rounded-full bg-gold"></div>
                Pricing Issues
              </div>
              <span class="text-[10px] text-slate-500 bg-strata-800 px-2 py-0.5 rounded">23</span>
            </div>
            <div class="space-y-3">
              <!-- Card 1 -->
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 hover:border-gold/30 transition-colors cursor-pointer">
                <div class="flex items-start justify-between mb-2">
                  <span class="text-[10px] text-gold bg-gold/10 px-1.5 py-0.5 rounded">r/SaaS</span>
                  <div class="flex items-center gap-1 text-slate-500">
                    <MessageSquare :size="10" />
                    <span class="text-[10px]">47</span>
                  </div>
                </div>
                <p class="text-xs text-slate-300 mb-2 line-clamp-2">
                  "Too expensive for solo devs. $20/mo is insane for what you get..."
                </p>
                <div class="flex items-center gap-2 text-[10px] text-slate-500">
                  <TrendingUp :size="10" class="text-gold" />
                  <span>+12 mentions this week</span>
                </div>
              </div>

              <!-- Card 2 -->
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 hover:border-gold/30 transition-colors cursor-pointer">
                <div class="flex items-start justify-between mb-2">
                  <span class="text-[10px] text-gold bg-gold/10 px-1.5 py-0.5 rounded">GitHub</span>
                  <div class="flex items-center gap-1 text-slate-500">
                    <Star :size="10" />
                    <span class="text-[10px]">23</span>
                  </div>
                </div>
                <p class="text-xs text-slate-300 mb-2 line-clamp-2">
                  "No free tier makes it impossible to evaluate properly"
                </p>
                <div class="flex items-center gap-2 text-[10px] text-slate-500">
                  <TrendingUp :size="10" class="text-gold" />
                  <span>+8 mentions this week</span>
                </div>
              </div>

              <!-- Card 3 (faded) -->
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 opacity-50">
                <div class="flex items-start justify-between mb-2">
                  <span class="text-[10px] text-gold bg-gold/10 px-1.5 py-0.5 rounded">App Store</span>
                </div>
                <p class="text-xs text-slate-400 line-clamp-2">
                  "Subscription model doesn't work for..."
                </p>
              </div>
            </div>
          </div>

          <!-- Opportunities Column (Featured) -->
          <div class="p-4 relative bg-strata-800/30">
            <div class="flex items-center justify-between mb-4">
              <div class="flex items-center gap-2 text-mint font-bold text-xs uppercase tracking-wider">
                <div class="w-2 h-2 rounded-full bg-mint animate-pulse"></div>
                Opportunities
              </div>
              <Zap :size="14" class="text-mint" />
            </div>

            <!-- Featured Card -->
            <div
              class="bg-strata-800 p-4 rounded-xl border border-mint/30 shadow-lg shadow-mint/5 relative overflow-hidden mb-3"
            >
              <div
                class="absolute top-0 right-0 bg-mint text-strata-950 text-[10px] font-bold px-2.5 py-1 rounded-bl-lg"
              >
                HIGH DEMAND
              </div>
              <div class="font-bold text-white mb-1">Offline Mode</div>
              <p class="text-xs text-slate-400 mb-3 leading-relaxed">
                42 users on Reddit asked for offline support in the last 30 days.
              </p>
              <div class="flex flex-wrap items-center gap-1.5 mb-3">
                <span class="px-2 py-0.5 rounded bg-strata-950 border border-strata-700 text-[10px] text-slate-400">
                  r/SaaS
                </span>
                <span class="px-2 py-0.5 rounded bg-strata-950 border border-strata-700 text-[10px] text-slate-400">
                  r/Entrepreneur
                </span>
                <span class="px-2 py-0.5 rounded bg-strata-950 border border-strata-700 text-[10px] text-slate-400">
                  GitHub
                </span>
              </div>
              <div class="pt-3 border-t border-strata-700 flex justify-between items-center">
                <div class="flex items-center gap-3">
                  <span class="text-xs text-mint font-mono">Score: 98</span>
                  <div class="h-1.5 w-16 bg-strata-700 rounded-full overflow-hidden">
                    <div class="h-full w-[98%] bg-mint rounded-full"></div>
                  </div>
                </div>
                <div
                  class="h-7 w-7 bg-mint rounded-lg flex items-center justify-center text-strata-950 hover:bg-mint-glow transition-colors cursor-pointer"
                >
                  <ArrowRight :size="14" />
                </div>
              </div>
            </div>

            <!-- Secondary Card -->
            <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 hover:border-mint/20 transition-colors cursor-pointer">
              <div class="flex items-center justify-between mb-2">
                <span class="text-[10px] text-mint bg-mint/10 px-1.5 py-0.5 rounded">TRENDING</span>
                <span class="text-xs text-mint font-mono">Score: 87</span>
              </div>
              <div class="font-bold text-sm text-white mb-1">API Webhooks</div>
              <p class="text-xs text-slate-400">28 requests across 3 platforms</p>
            </div>

            <!-- Tertiary Card (faded) -->
            <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 opacity-50 mt-3">
              <div class="flex items-center justify-between mb-1">
                <span class="text-[10px] text-slate-500 bg-strata-700 px-1.5 py-0.5 rounded">NEW</span>
                <span class="text-xs text-slate-500 font-mono">Score: 72</span>
              </div>
              <div class="font-bold text-sm text-slate-400">Dark Mode</div>
            </div>
          </div>

          <!-- UX Friction Column -->
          <div class="p-4 relative group overflow-hidden">
            <div
              class="absolute inset-0 bg-pain/5 opacity-0 group-hover:opacity-100 transition-opacity"
            ></div>
            <div class="flex items-center justify-between mb-4">
              <div class="flex items-center gap-2 text-pain font-bold text-xs uppercase tracking-wider">
                <div class="w-2 h-2 rounded-full bg-pain"></div>
                UX Friction
              </div>
              <span class="text-[10px] text-slate-500 bg-strata-800 px-2 py-0.5 rounded">18</span>
            </div>
            <div class="space-y-3">
              <!-- Card 1 -->
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 hover:border-pain/30 transition-colors cursor-pointer">
                <div class="flex items-start justify-between mb-2">
                  <span class="text-[10px] text-pain bg-pain/10 px-1.5 py-0.5 rounded">BUG</span>
                  <div class="flex items-center gap-1 text-pain">
                    <AlertCircle :size="10" />
                    <span class="text-[10px]">Critical</span>
                  </div>
                </div>
                <p class="text-xs text-slate-300 mb-2 line-clamp-2">
                  "Mobile view is completely broken on iOS Safari, can't scroll..."
                </p>
                <div class="flex items-center gap-2 text-[10px] text-slate-500">
                  <TrendingUp :size="10" class="text-pain" />
                  <span>+31 reports this month</span>
                </div>
              </div>

              <!-- Card 2 -->
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 hover:border-pain/30 transition-colors cursor-pointer">
                <div class="flex items-start justify-between mb-2">
                  <span class="text-[10px] text-pain bg-pain/10 px-1.5 py-0.5 rounded">UX</span>
                  <div class="flex items-center gap-1 text-slate-500">
                    <MessageSquare :size="10" />
                    <span class="text-[10px]">19</span>
                  </div>
                </div>
                <p class="text-xs text-slate-300 mb-2 line-clamp-2">
                  "The onboarding flow is confusing, took me 20 mins to setup"
                </p>
                <div class="flex items-center gap-2 text-[10px] text-slate-500">
                  <TrendingUp :size="10" class="text-pain" />
                  <span>+7 mentions this week</span>
                </div>
              </div>

              <!-- Card 3 (faded) -->
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 opacity-50">
                <div class="flex items-start justify-between mb-2">
                  <span class="text-[10px] text-pain bg-pain/10 px-1.5 py-0.5 rounded">PERF</span>
                </div>
                <p class="text-xs text-slate-400 line-clamp-2">
                  "Dashboard takes forever to load..."
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- Bottom Stats Bar -->
        <div class="bg-strata-950/60 border-t border-strata-700 px-4 py-2.5 flex items-center justify-between text-xs text-slate-500">
          <div class="flex items-center gap-4">
            <span class="flex items-center gap-1.5">
              <div class="w-2 h-2 rounded-full bg-mint"></div>
              <span class="text-slate-400">12 high-impact</span>
            </span>
            <span class="hidden sm:flex items-center gap-1.5">
              <div class="w-2 h-2 rounded-full bg-gold"></div>
              <span class="text-slate-400">23 pricing</span>
            </span>
            <span class="hidden sm:flex items-center gap-1.5">
              <div class="w-2 h-2 rounded-full bg-pain"></div>
              <span class="text-slate-400">18 bugs</span>
            </span>
          </div>
          <div class="flex items-center gap-2 text-mint">
            <span class="font-medium">Last updated: 2 min ago</span>
            <div class="w-1.5 h-1.5 rounded-full bg-mint animate-pulse"></div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
