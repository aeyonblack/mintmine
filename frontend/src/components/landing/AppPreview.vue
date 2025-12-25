<script setup lang="ts">
import { Search, ArrowRight } from 'lucide-vue-next'
</script>

<template>
  <section class="relative px-4 sm:px-6 lg:px-8 pb-20 sm:pb-32">
    <div class="max-w-5xl mx-auto animate-fade-up" style="animation-delay: 400ms">
      <!-- Glow Effect -->
      <div
        class="absolute -inset-4 bg-gradient-to-r from-mint/20 via-mint/10 to-blue-600/20 rounded-3xl blur-2xl opacity-40"
      ></div>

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
            <div class="w-3 h-3 rounded-full bg-strata-800 border border-red-500/50"></div>
            <div class="w-3 h-3 rounded-full bg-strata-800 border border-yellow-500/50"></div>
            <div class="w-3 h-3 rounded-full bg-strata-800 border border-green-500/50"></div>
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

          <div class="w-[52px]"></div>
        </div>

        <!-- Content Grid -->
        <div
          class="grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x divide-strata-700 min-h-[320px] md:min-h-[380px] bg-strata-900/80 backdrop-blur"
        >
          <!-- Pricing Issues Column -->
          <div class="p-5 relative group">
            <div
              class="absolute inset-0 bg-gold/5 opacity-0 group-hover:opacity-100 transition-opacity"
            ></div>
            <div
              class="flex items-center gap-2 mb-4 text-gold font-bold text-xs uppercase tracking-wider"
            >
              <div class="w-2 h-2 rounded-full bg-gold"></div>
              Pricing Issues
            </div>
            <div class="space-y-3">
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700">
                <div class="h-2 w-20 bg-strata-600 rounded mb-2"></div>
                <div class="h-2 w-full bg-strata-700/50 rounded"></div>
                <div class="mt-2 text-xs text-slate-500">
                  "Too expensive for solo devs..."
                </div>
              </div>
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 opacity-60">
                <div class="h-2 w-16 bg-strata-600 rounded mb-2"></div>
                <div class="h-2 w-3/4 bg-strata-700/50 rounded"></div>
              </div>
            </div>
          </div>

          <!-- Opportunities Column (Featured) -->
          <div class="p-5 relative bg-strata-800/30">
            <div
              class="flex items-center gap-2 mb-4 text-mint font-bold text-xs uppercase tracking-wider"
            >
              <div class="w-2 h-2 rounded-full bg-mint animate-pulse"></div>
              Opportunities
            </div>
            <div
              class="bg-strata-800 p-4 rounded-xl border border-mint/30 shadow-lg shadow-mint/5 relative overflow-hidden"
            >
              <div
                class="absolute top-0 right-0 bg-mint text-strata-950 text-[10px] font-bold px-2.5 py-1 rounded-bl-lg"
              >
                HIGH DEMAND
              </div>
              <div class="font-semibold text-white mb-1">Offline Mode</div>
              <p class="text-xs text-slate-400 mb-3 leading-relaxed">
                42 users on Reddit asked for offline support in the last 30 days.
              </p>
              <div class="flex flex-wrap items-center gap-2 mt-2">
                <div
                  class="px-2 py-0.5 rounded bg-strata-950 border border-strata-700 text-[10px] text-slate-400"
                >
                  r/SaaS
                </div>
                <div
                  class="px-2 py-0.5 rounded bg-strata-950 border border-strata-700 text-[10px] text-slate-400"
                >
                  GitHub
                </div>
              </div>
              <div
                class="mt-4 pt-3 border-t border-strata-700 flex justify-between items-center"
              >
                <span class="text-xs text-mint font-mono">Impact Score: 98</span>
                <div
                  class="h-7 w-7 bg-mint rounded-lg flex items-center justify-center text-strata-950 hover:bg-mint-glow transition-colors cursor-pointer"
                >
                  <ArrowRight :size="14" />
                </div>
              </div>
            </div>
          </div>

          <!-- UX Friction Column -->
          <div class="p-5 relative group">
            <div
              class="absolute inset-0 bg-pain/5 opacity-0 group-hover:opacity-100 transition-opacity"
            ></div>
            <div
              class="flex items-center gap-2 mb-4 text-pain font-bold text-xs uppercase tracking-wider"
            >
              <div class="w-2 h-2 rounded-full bg-pain"></div>
              UX Friction
            </div>
            <div class="space-y-3">
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700">
                <div class="h-2 w-24 bg-strata-600 rounded mb-2"></div>
                <div class="text-xs text-slate-500">"Mobile view is broken on..."</div>
              </div>
              <div class="bg-strata-800 p-3 rounded-lg border border-strata-700 opacity-60">
                <div class="h-2 w-16 bg-strata-600 rounded mb-2"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
