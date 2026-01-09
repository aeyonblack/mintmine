<script setup lang="ts">
import { Database, Plus } from 'lucide-vue-next'
import RedditLogo from '@/assets/reddit-color-svgrepo-com.svg'
import AppStoreLogo from '@/assets/apple-app-store-svgrepo-com.svg'
import GooglePlayLogo from '@/assets/google-play-svgrepo-com.svg'
import ProductHuntLogo from '@/assets/product-hunt-vertical-logo-red.png'
</script>

<template>
  <section id="sources" class="relative px-4 sm:px-6 lg:px-8 py-20 sm:py-28 overflow-hidden">
    <div class="relative max-w-5xl mx-auto">
      <!-- Section Header -->
      <div class="text-center mb-16 sm:mb-20">
        <div
          class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-strata-800/80 border border-strata-700 text-xs font-medium text-mint mb-6"
        >
          <Database :size="12" />
          <span>Data Sources</span>
        </div>

        <h2 class="text-3xl sm:text-4xl md:text-5xl font-black text-white mb-5 tracking-tight">
          We Mine
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-mint to-mint-glow">
            Everywhere
          </span>
        </h2>
        <p class="text-slate-400 text-lg sm:text-xl max-w-2xl mx-auto leading-relaxed">
          Real complaints from real users.
        </p>
      </div>

      <!-- Data Sources - Stacked Rows -->
      <div class="space-y-4">
        <!-- Reddit -->
        <div
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 min-h-[100px]"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-xl bg-strata-800 flex items-center justify-center flex-shrink-0 shadow-lg shadow-black/30 p-2.5"
            >
              <img :src="RedditLogo" alt="Reddit" class="w-full h-full object-contain" />
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-lg sm:text-xl font-extrabold text-white mb-1">Reddit</h3>
              <p class="text-slate-400 text-sm">
                Where users rant honestly. Unfiltered pain from r/SaaS, r/startups, and thousands more.
              </p>
            </div>

            <!-- Sample Card -->
            <div
              class="hidden lg:block w-72 bg-[#1A1A1B] rounded-lg p-3 border border-[#343536] flex-shrink-0"
            >
              <div class="flex items-center gap-2 mb-1.5">
                <span class="text-[#818384] text-xs">r/SaaS</span>
                <span class="text-[#818384] text-xs">•</span>
                <span class="text-[#818384] text-xs">4h</span>
              </div>
              <p class="text-[#D7DADC] text-sm font-medium leading-snug truncate">
                Why do all PM tools feel the same? Just want simple...
              </p>
              <div class="flex items-center gap-3 mt-2">
                <span class="text-xs text-[#FF4500] font-medium">↑ 847</span>
                <span class="text-xs text-[#818384]">234 comments</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Hacker News -->
        <div
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 min-h-[100px]"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-xl bg-strata-800 flex items-center justify-center flex-shrink-0 shadow-lg shadow-black/30"
            >
              <svg
                viewBox="0 0 24 24"
                class="w-8 h-8 sm:w-10 sm:h-10 text-[#FF6600]"
                fill="currentColor"
              >
                <path
                  d="M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"
                />
              </svg>
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-lg sm:text-xl font-extrabold text-white mb-1">Hacker News</h3>
              <p class="text-slate-400 text-sm">
                Tech discussions, Show HN posts, and Ask HN threads from builders and founders.
              </p>
            </div>

            <!-- Sample Card -->
            <div
              class="hidden lg:block w-72 bg-[#f6f6ef] rounded-lg p-3 border border-[#ff6600]/20 flex-shrink-0"
            >
              <div class="flex items-start gap-2 mb-1">
                <span class="text-[#FF6600] text-xs font-bold">▲</span>
                <div class="flex-1 min-w-0">
                  <p class="text-[#000000] text-sm font-medium leading-snug">
                    Ask HN: Why do all project management tools feel bloated?
                  </p>
                </div>
              </div>
              <div class="flex items-center gap-2 text-[#828282] text-xs">
                <span>234 points</span>
                <span>•</span>
                <span>167 comments</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Product Hunt -->
        <div
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 min-h-[100px]"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-xl bg-strata-800 flex items-center justify-center flex-shrink-0 shadow-lg shadow-black/30 p-2"
            >
              <img :src="ProductHuntLogo" alt="Product Hunt" class="w-full h-full object-contain" />
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-lg sm:text-xl font-extrabold text-white mb-1">Product Hunt</h3>
              <p class="text-slate-400 text-sm">
                Launch feedback, feature requests, and real first impressions from early adopters.
              </p>
            </div>

            <!-- Sample Card -->
            <div
              class="hidden lg:block w-72 bg-white rounded-lg p-3 border border-[#e8e8e8] flex-shrink-0"
            >
              <div class="flex items-start gap-2 mb-2">
                <div
                  class="w-6 h-6 rounded-full bg-gradient-to-br from-orange-400 to-red-500 flex items-center justify-center flex-shrink-0"
                >
                  <span class="text-[10px] font-bold text-white">JD</span>
                </div>
                <div class="flex-1 min-w-0">
                  <p class="text-[#000000] text-xs font-semibold">@johndoe</p>
                  <p class="text-[#6b6b6b] text-xs mt-0.5">Maker</p>
                </div>
              </div>
              <p class="text-[#000000] text-xs line-clamp-2">
                Love the concept! Would be perfect if it had Slack integration...
              </p>
              <div class="flex items-center gap-2 mt-2">
                <span class="text-[#DA552F] text-xs font-semibold">▲ 47</span>
              </div>
            </div>
          </div>
        </div>

        <!-- App Store -->
        <div
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 min-h-[100px]"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-xl bg-strata-800 flex items-center justify-center flex-shrink-0 shadow-lg shadow-black/30 p-2.5"
            >
              <img :src="AppStoreLogo" alt="App Store" class="w-full h-full object-contain" />
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-lg sm:text-xl font-extrabold text-white mb-1">App Store</h3>
              <p class="text-slate-400 text-sm">
                1-3 star iOS reviews. The brutal truth Apple users won't sugarcoat.
              </p>
            </div>

            <!-- Sample Card -->
            <div
              class="hidden lg:block w-72 bg-[#1c1c1e] rounded-xl p-3 border border-[#38383a] flex-shrink-0"
            >
              <div class="flex items-center gap-1 mb-1.5">
                <svg class="w-3 h-3 text-[#FFD60A]" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                  />
                </svg>
                <svg class="w-3 h-3 text-[#FFD60A]" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                  />
                </svg>
                <svg class="w-3 h-3 text-[#48484a]" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                  />
                </svg>
                <svg class="w-3 h-3 text-[#48484a]" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                  />
                </svg>
                <svg class="w-3 h-3 text-[#48484a]" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                  />
                </svg>
              </div>
              <p class="text-white text-xs font-semibold">Needs offline mode</p>
              <p class="text-[#8e8e93] text-[11px] mt-0.5 line-clamp-1">
                Can't use on my commute. Please add offline...
              </p>
            </div>
          </div>
        </div>

        <!-- Google Play -->
        <div
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 min-h-[100px]"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-xl bg-strata-800 flex items-center justify-center flex-shrink-0 shadow-lg shadow-black/30 p-2.5"
            >
              <img :src="GooglePlayLogo" alt="Google Play" class="w-full h-full object-contain" />
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-lg sm:text-xl font-extrabold text-white mb-1">Google Play</h3>
              <p class="text-slate-400 text-sm">
                Android reviews with device-specific bugs and feature requests.
              </p>
            </div>

            <!-- Sample Card -->
            <div
              class="hidden lg:block w-72 bg-[#202124] rounded-lg p-3 border border-[#3c4043] flex-shrink-0"
            >
              <div class="flex items-center gap-2 mb-1.5">
                <div
                  class="w-6 h-6 rounded-full bg-gradient-to-br from-teal-400 to-cyan-600 flex items-center justify-center"
                >
                  <span class="text-[10px] font-medium text-white">M</span>
                </div>
                <div class="flex items-center gap-1">
                  <div class="flex">
                    <svg class="w-2.5 h-2.5 text-[#FBBC04]" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                      />
                    </svg>
                    <svg class="w-2.5 h-2.5 text-[#FBBC04]" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                      />
                    </svg>
                    <svg class="w-2.5 h-2.5 text-[#5f6368]" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                      />
                    </svg>
                    <svg class="w-2.5 h-2.5 text-[#5f6368]" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                      />
                    </svg>
                    <svg class="w-2.5 h-2.5 text-[#5f6368]" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
                      />
                    </svg>
                  </div>
                </div>
              </div>
              <p class="text-[#bdc1c6] text-xs line-clamp-2">
                Battery drain is insane. Uses 40% even in background...
              </p>
            </div>
          </div>
        </div>

        <!-- More Platforms Coming -->
        <div
          class="relative bg-strata-900/40 backdrop-blur-sm rounded-2xl border border-dashed border-strata-700/50 p-5 sm:p-6 min-h-[100px]"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Plus Icon -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-strata-800/80 flex items-center justify-center flex-shrink-0"
            >
              <Plus :size="28" class="text-slate-500" />
            </div>

            <!-- Content -->
            <div class="flex-1">
              <h3 class="text-xl sm:text-2xl font-extrabold text-slate-400 mb-1">
                And More Coming
              </h3>
              <p class="text-slate-500 text-sm sm:text-base">
                YouTube comments, Twitter discussions, Chrome Web Store reviews, GitHub issues, and
                more sources on the roadmap.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
