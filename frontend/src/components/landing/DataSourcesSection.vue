<script setup lang="ts">
import { Database, Plus } from 'lucide-vue-next'
</script>

<template>
  <section class="relative px-4 sm:px-6 lg:px-8 py-20 sm:py-28 overflow-hidden">
    <!-- Background accent -->
    <div
      class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[1000px] h-[600px] bg-mint/5 rounded-full blur-[150px] pointer-events-none"
    ></div>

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
          Real complaints from real users. No surveys, no bias.
        </p>
      </div>

      <!-- Data Sources - Stacked Rows -->
      <div class="space-y-4">
        <!-- Reddit -->
        <div
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 hover:border-[#FF4500]/30 transition-all duration-300"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-[#FF4500] flex items-center justify-center flex-shrink-0 shadow-lg shadow-[#FF4500]/20"
            >
              <svg viewBox="0 0 24 24" class="w-8 h-8 sm:w-9 sm:h-9 text-white" fill="currentColor">
                <path
                  d="M12 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0zm5.01 4.744c.688 0 1.25.561 1.25 1.249a1.25 1.25 0 0 1-2.498.056l-2.597-.547-.8 3.747c1.824.07 3.48.632 4.674 1.488.308-.309.73-.491 1.207-.491.968 0 1.754.786 1.754 1.754 0 .716-.435 1.333-1.01 1.614a3.111 3.111 0 0 1 .042.52c0 2.694-3.13 4.87-7.004 4.87-3.874 0-7.004-2.176-7.004-4.87 0-.183.015-.366.043-.534A1.748 1.748 0 0 1 4.028 12c0-.968.786-1.754 1.754-1.754.463 0 .898.196 1.207.49 1.207-.883 2.878-1.43 4.744-1.487l.885-4.182a.342.342 0 0 1 .14-.197.35.35 0 0 1 .238-.042l2.906.617a1.214 1.214 0 0 1 1.108-.701zM9.25 12C8.561 12 8 12.562 8 13.25c0 .687.561 1.248 1.25 1.248.687 0 1.248-.561 1.248-1.249 0-.688-.561-1.249-1.249-1.249zm5.5 0c-.687 0-1.248.561-1.248 1.25 0 .687.561 1.248 1.249 1.248.688 0 1.249-.561 1.249-1.249 0-.687-.562-1.249-1.25-1.249zm-5.466 3.99a.327.327 0 0 0-.231.094.33.33 0 0 0 0 .463c.842.842 2.484.913 2.961.913.477 0 2.105-.056 2.961-.913a.361.361 0 0 0 .029-.463.33.33 0 0 0-.464 0c-.547.533-1.684.73-2.512.73-.828 0-1.979-.196-2.512-.73a.326.326 0 0 0-.232-.095z"
                />
              </svg>
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-xl sm:text-2xl font-bold text-white mb-1">Reddit</h3>
              <p class="text-slate-400 text-sm sm:text-base">
                Where users rant honestly. Unfiltered pain from r/SaaS, r/startups, and thousands
                more.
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

        <!-- GitHub -->
        <div
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 hover:border-[#238636]/30 transition-all duration-300"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-[#24292e] flex items-center justify-center flex-shrink-0 shadow-lg shadow-black/30"
            >
              <svg viewBox="0 0 24 24" class="w-8 h-8 sm:w-9 sm:h-9 text-white" fill="currentColor">
                <path
                  d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"
                />
              </svg>
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-xl sm:text-2xl font-bold text-white mb-1">GitHub Issues</h3>
              <p class="text-slate-400 text-sm sm:text-base">
                Feature requests labeled "wontfix". Your competitor's rejected gold.
              </p>
            </div>

            <!-- Sample Card -->
            <div
              class="hidden lg:block w-72 bg-[#0d1117] rounded-lg p-3 border border-[#30363d] flex-shrink-0"
            >
              <div class="flex items-center gap-2 mb-1.5">
                <svg class="w-4 h-4 text-[#3fb950]" fill="currentColor" viewBox="0 0 16 16">
                  <path
                    d="M8 9.5a1.5 1.5 0 100-3 1.5 1.5 0 000 3z M8 0a8 8 0 100 16A8 8 0 008 0zM1.5 8a6.5 6.5 0 1113 0 6.5 6.5 0 01-13 0z"
                  />
                </svg>
                <span class="text-[#58a6ff] text-sm font-medium truncate"
                  >Feature: Dark mode for mobile</span
                >
              </div>
              <div class="flex items-center gap-2 mt-2">
                <span
                  class="px-2 py-0.5 rounded-full text-[10px] font-medium bg-[#238636]/20 text-[#3fb950] border border-[#238636]/40"
                >
                  enhancement
                </span>
                <span class="text-[#8b949e] text-xs">#1234</span>
              </div>
            </div>
          </div>
        </div>

        <!-- YouTube -->
        <div
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 hover:border-[#FF0000]/30 transition-all duration-300"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-[#FF0000] flex items-center justify-center flex-shrink-0 shadow-lg shadow-[#FF0000]/20"
            >
              <svg viewBox="0 0 24 24" class="w-8 h-8 sm:w-9 sm:h-9 text-white" fill="currentColor">
                <path
                  d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"
                />
              </svg>
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-xl sm:text-2xl font-bold text-white mb-1">YouTube</h3>
              <p class="text-slate-400 text-sm sm:text-base">
                Comments on competitor reviews. Raw reactions to what's missing.
              </p>
            </div>

            <!-- Sample Card -->
            <div
              class="hidden lg:block w-72 bg-[#0f0f0f] rounded-lg p-3 border border-[#272727] flex-shrink-0"
            >
              <div class="flex items-start gap-2">
                <div
                  class="w-6 h-6 rounded-full bg-gradient-to-br from-purple-400 to-pink-500 flex-shrink-0"
                ></div>
                <div class="flex-1 min-w-0">
                  <p class="text-white text-xs font-medium">@techreviewer</p>
                  <p class="text-[#aaa] text-xs mt-1 line-clamp-2">
                    Great review but you missed the biggest issue - no API access...
                  </p>
                  <div class="flex items-center gap-3 mt-1.5 text-[#aaa]">
                    <span class="text-[10px]">👍 142</span>
                    <span class="text-[10px]">2 days ago</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- App Store -->
        <div
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 hover:border-[#0071E3]/30 transition-all duration-300"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-gradient-to-br from-[#2997FF] to-[#0071E3] flex items-center justify-center flex-shrink-0 shadow-lg shadow-[#0071E3]/20"
            >
              <svg viewBox="0 0 24 24" class="w-7 h-7 sm:w-8 sm:h-8 text-white" fill="currentColor">
                <path
                  d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.81-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M13 3.5c.73-.83 1.94-1.46 2.94-1.5.13 1.17-.34 2.35-1.04 3.19-.69.85-1.83 1.51-2.95 1.42-.15-1.15.41-2.35 1.05-3.11z"
                />
              </svg>
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-xl sm:text-2xl font-bold text-white mb-1">App Store</h3>
              <p class="text-slate-400 text-sm sm:text-base">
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
          class="group relative bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-5 sm:p-6 hover:border-[#34A853]/30 transition-all duration-300"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Logo -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-white flex items-center justify-center flex-shrink-0 shadow-lg p-2.5"
            >
              <svg viewBox="0 0 24 24" class="w-full h-full">
                <path
                  fill="#EA4335"
                  d="M3.609 1.814L13.792 12 3.61 22.186a.996.996 0 0 1-.61-.92V2.734a1 1 0 0 1 .609-.92z"
                />
                <path
                  fill="#FBBC04"
                  d="M20.392 10.627L16.56 8.53 13.792 12l2.768 3.47 3.832-2.097c.715-.39.715-1.356 0-1.746z"
                />
                <path
                  fill="#4285F4"
                  d="M3.609 1.814l10.183 10.183 2.768-3.467L5.045.525a1.184 1.184 0 0 0-1.436 1.29z"
                />
                <path
                  fill="#34A853"
                  d="M13.792 12L3.609 22.186a1.18 1.18 0 0 0 1.436 1.29L16.56 15.47 13.792 12z"
                />
              </svg>
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-xl sm:text-2xl font-bold text-white mb-1">Google Play</h3>
              <p class="text-slate-400 text-sm sm:text-base">
                Android reviews with device-specific bugs. The fragmentation frustration.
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
          class="relative bg-strata-900/40 backdrop-blur-sm rounded-2xl border border-dashed border-strata-700/50 p-5 sm:p-6"
        >
          <div class="flex items-center gap-4 sm:gap-6">
            <!-- Plus Icon -->
            <div
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-strata-800/80 border border-strata-700 flex items-center justify-center flex-shrink-0"
            >
              <Plus :size="28" class="text-slate-500" />
            </div>

            <!-- Content -->
            <div class="flex-1">
              <h3 class="text-xl sm:text-2xl font-bold text-slate-400 mb-1">And More Coming</h3>
              <p class="text-slate-500 text-sm sm:text-base">
                Product Hunt launches, Chrome Web Store reviews, Hacker News threads, and more
                sources on the roadmap.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
