<script setup lang="ts">
import { Database, Plus } from 'lucide-vue-next'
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
              <h3 class="text-xl sm:text-2xl font-extrabold text-white mb-1">Reddit</h3>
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
              <h3 class="text-xl sm:text-2xl font-extrabold text-white mb-1">GitHub Issues</h3>
              <p class="text-slate-400 text-sm sm:text-base">
                Feature requests, bugs and open issues from competitors.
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
              <h3 class="text-xl sm:text-2xl font-extrabold text-white mb-1">YouTube</h3>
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
              class="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-[#0D96F6] flex items-center justify-center flex-shrink-0 shadow-lg shadow-[#0D96F6]/20"
            >
              <svg role="img" viewBox="0 0 24 24" class="w-7 h-7 sm:w-8 sm:h-8" fill="white">
                <path
                  d="M8.8086 14.9194l6.1107-11.0368c.0837-.1513.1682-.302.2437-.4584.0685-.142.1267-.2854.1646-.4403.0803-.3259.0588-.6656-.066-.9767-.1238-.3095-.3417-.5678-.6201-.7355a1.4175 1.4175 0 0 0-.921-.1924c-.3207.043-.6135.1935-.8443.4288-.1094.1118-.1996.2361-.2832.369-.092.1463-.175.2979-.259.4492l-.3864.6979-.3865-.6979c-.0837-.1515-.1667-.303-.2587-.4492-.0837-.1329-.1739-.2572-.2835-.369-.2305-.2353-.5233-.3857-.844-.429a1.4181 1.4181 0 0 0-.921.1926c-.2784.1677-.4964.426-.6203.7355-.1246.311-.1461.6508-.066.9767.038.155.0962.2984.1648.4403.0753.1564.1598.307.2437.4584l1.248 2.2543-4.8625 8.7825H2.0295c-.1676 0-.3351-.0007-.5026.0092-.1522.009-.3004.0284-.448.0714-.3108.0906-.5822.2798-.7783.548-.195.2665-.3006.5929-.3006.9279 0 .3352.1057.6612.3006.9277.196.2683.4675.4575.7782.548.1477.043.296.0623.4481.0715.1675.01.335.009.5026.009h13.0974c.0171-.0357.059-.1294.1-.2697.415-1.4151-.6156-2.843-2.0347-2.843zM3.113 18.5418l-.7922 1.5008c-.0818.1553-.1644.31-.2384.4705-.067.1458-.124.293-.1611.452-.0785.3346-.0576.6834.0645 1.0029.1212.3175.3346.583.607.7549.2727.172.5891.2416.9013.1975.3139-.044.6005-.1986.8263-.4402.1072-.1148.1954-.2424.2772-.3787.0902-.1503.1714-.3059.2535-.4612L6 19.4636c-.0896-.149-.9473-1.4704-2.887-.9218m20.5861-3.0056a1.4707 1.4707 0 0 0-.779-.5407c-.1476-.0425-.2961-.0616-.4483-.0705-.1678-.0099-.3352-.0091-.503-.0091H18.648l-4.3891-7.817c-.6655.7005-.9632 1.485-1.0773 2.1976-.1655 1.0333.0367 2.0934.546 3.0004l5.2741 9.3933c.084.1494.167.299.2591.4435.0837.131.1739.2537.2836.364.231.2323.5238.3809.8449.4232.3192.0424.643-.0244.9217-.1899.2784-.1653.4968-.4204.621-.7257.1246-.3072.146-.6425.0658-.9641-.0381-.1529-.0962-.2945-.165-.4346-.0753-.1543-.1598-.303-.2438-.4524l-1.216-2.1662h1.596c.1677 0 .3351.0009.5029-.009.1522-.009.3007-.028.4483-.0705a1.4707 1.4707 0 0 0 .779-.5407A1.5386 1.5386 0 0 0 24 16.452a1.539 1.539 0 0 0-.3009-.9158Z"
                />
              </svg>
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-xl sm:text-2xl font-extrabold text-white mb-1">App Store</h3>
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
              <svg viewBox="0 -0.5 408 467.8" class="w-full h-full">
                <defs>
                  <linearGradient
                    id="gp-green"
                    gradientUnits="userSpaceOnUse"
                    x2="261.746"
                    y1="112.094"
                    y2="112.094"
                  >
                    <stop offset="0" stop-color="#63be6b" />
                    <stop offset=".506" stop-color="#5bbc6a" />
                    <stop offset="1" stop-color="#4ab96a" />
                  </linearGradient>
                  <linearGradient
                    id="gp-blue"
                    gradientUnits="userSpaceOnUse"
                    x1=".152"
                    x2="179.896"
                    y1="223.393"
                    y2="223.393"
                  >
                    <stop offset="0" stop-color="#3ec6f2" />
                    <stop offset="1" stop-color="#45afe3" />
                  </linearGradient>
                  <linearGradient
                    id="gp-yellow"
                    gradientUnits="userSpaceOnUse"
                    x1="179.896"
                    x2="407.976"
                    y1="229.464"
                    y2="229.464"
                  >
                    <stop offset="0" stop-color="#faa51a" />
                    <stop offset=".387" stop-color="#fab716" />
                    <stop offset=".741" stop-color="#fac412" />
                    <stop offset="1" stop-color="#fac80f" />
                  </linearGradient>
                  <linearGradient
                    id="gp-red"
                    gradientUnits="userSpaceOnUse"
                    x1="1.744"
                    x2="272.296"
                    y1="345.521"
                    y2="345.521"
                  >
                    <stop offset="0" stop-color="#ec3b50" />
                    <stop offset="1" stop-color="#e7515b" />
                  </linearGradient>
                </defs>
                <path
                  d="M261.7 142.3L15 1.3C11.9-.5 8-.4 5 1.4c-3.1 1.8-5 5-5 8.6 0 0 .1 13 .2 34.4l179.7 179.7z"
                  fill="url(#gp-green)"
                />
                <path d="M.2 44.4C.5 121.6 1.4 309 1.8 402.3L180 224.1z" fill="url(#gp-blue)" />
                <path
                  d="M402.9 223l-141.2-80.7-81.9 81.8 92.4 92.4L403 240.3c3.1-1.8 5-5.1 5-8.6 0-3.6-2-6.9-5.1-8.7z"
                  fill="url(#gp-yellow)"
                />
                <path
                  d="M1.7 402.3c.2 33.3.3 54.6.3 54.6 0 3.6 1.9 6.9 5 8.6 3.1 1.8 6.9 1.8 10 0l255.3-148.9-92.4-92.4z"
                  fill="url(#gp-red)"
                />
              </svg>
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <h3 class="text-xl sm:text-2xl font-extrabold text-white mb-1">Google Play</h3>
              <p class="text-slate-400 text-sm sm:text-base">
                Android reviews with device-specific bugs.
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
              <h3 class="text-xl sm:text-2xl font-extrabold text-slate-400 mb-1">
                And More Coming
              </h3>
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
