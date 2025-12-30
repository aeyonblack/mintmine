<script setup lang="ts">
import { Pickaxe, ArrowDown, Filter, Brain, ChevronRight } from 'lucide-vue-next'
</script>

<template>
  <section
    id="pipeline"
    class="relative px-4 sm:px-6 lg:px-8 py-20 sm:py-28 border-t border-strata-800 overflow-hidden"
  >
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
      <div class="text-center mb-16 sm:mb-20">
        <div
          class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-strata-800/80 border border-strata-700 text-xs font-medium text-mint mb-6"
        >
          <Pickaxe :size="12" />
          <span>The Pipeline</span>
        </div>

        <h2 class="text-4xl sm:text-5xl md:text-6xl font-black text-white mb-6 tracking-tight">
          Raw Data
          <ChevronRight :size="40" class="inline text-slate-600 mx-2" />
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-mint to-mint-glow">
            Golden Insights
          </span>
        </h2>
        <p class="text-slate-400 text-lg max-w-xl mx-auto">
          A three-stage pipeline that turns noise into signal.
        </p>
      </div>

      <!-- Pipeline Visualization -->
      <div class="relative">
        <!-- Connecting Line (Desktop) -->
        <div
          class="hidden lg:block absolute top-1/2 left-0 right-0 h-px bg-gradient-to-r from-transparent via-strata-700 to-transparent -translate-y-1/2 z-0"
        ></div>

        <div class="grid lg:grid-cols-3 gap-6 lg:gap-4">
          <!-- Stage 1: Ingest -->
          <div class="relative group flex">
            <div
              class="relative bg-strata-900/90 backdrop-blur-sm rounded-2xl border border-strata-700 p-6 hover:border-mint/30 transition-all duration-300 z-10 flex flex-col w-full"
            >
              <!-- Stage Number -->
              <div
                class="absolute -top-3 left-6 px-3 py-1 bg-mint text-strata-950 text-xs font-bold rounded-full"
              >
                STAGE 01
              </div>

              <!-- Icon -->
              <div
                class="w-14 h-14 rounded-xl bg-mint/10 border border-mint/20 flex items-center justify-center mb-5 mt-2"
              >
                <Pickaxe :size="28" class="text-mint" />
              </div>

              <h3 class="text-2xl font-extrabold text-white mb-3">Ingest</h3>

              <!-- Terminal-like display -->
              <div class="bg-strata-950 rounded-lg p-3 font-mono text-xs mb-4 border border-strata-800 h-[140px]">
                <div class="flex items-center gap-2 text-slate-500 mb-2">
                  <span class="text-mint">$</span>
                  <span>mintmine scrape --sources</span>
                </div>
                <div class="space-y-1 text-slate-400">
                  <div class="flex items-center gap-2">
                    <span class="text-mint">✓</span>
                    <span>reddit/r/SaaS</span>
                  </div>
                  <div class="flex items-center gap-2">
                    <span class="text-mint">✓</span>
                    <span>github/issues</span>
                  </div>
                  <div class="flex items-center gap-2">
                    <span class="text-mint">✓</span>
                    <span>appstore/reviews</span>
                  </div>
                  <div class="flex items-center gap-2">
                    <span class="text-mint">✓</span>
                    <span>youtube/comments</span>
                  </div>
                </div>
              </div>

              <p class="text-slate-400 text-sm flex-1">
                Continuous scraping from 6+ platforms. Real-time data ingestion via async workers.
              </p>

              <!-- Stats -->
              <div class="mt-4 pt-4 border-t border-strata-800">
                <div class="flex items-baseline gap-2">
                  <span class="text-3xl font-black text-white">50K+</span>
                  <span class="text-slate-500 text-sm">posts/day</span>
                </div>
              </div>
            </div>

            <!-- Arrow (Mobile) -->
            <div class="lg:hidden flex justify-center my-4">
              <ArrowDown :size="24" class="text-strata-600" />
            </div>
          </div>

          <!-- Stage 2: Filter -->
          <div class="relative group flex">
            <div
              class="relative bg-strata-900/90 backdrop-blur-sm rounded-2xl border border-strata-700 p-6 hover:border-pain/30 transition-all duration-300 z-10 flex flex-col w-full"
            >
              <!-- Stage Number -->
              <div
                class="absolute -top-3 left-6 px-3 py-1 bg-pain text-white text-xs font-bold rounded-full"
              >
                STAGE 02
              </div>

              <!-- Icon -->
              <div
                class="w-14 h-14 rounded-xl bg-pain/10 border border-pain/20 flex items-center justify-center mb-5 mt-2"
              >
                <Filter :size="28" class="text-pain" />
              </div>

              <h3 class="text-2xl font-extrabold text-white mb-3">Filter</h3>

              <!-- Terminal-like display -->
              <div class="bg-strata-950 rounded-lg p-3 font-mono text-xs mb-4 border border-strata-800 h-[140px]">
                <div class="flex items-center gap-2 text-slate-500 mb-2">
                  <span class="text-pain">$</span>
                  <span>model.filter()</span>
                </div>
                <div class="space-y-1">
                  <div class="text-slate-500">
                    <span class="text-slate-400">model:</span> all-MiniLM-L6-v2
                  </div>
                  <div class="text-slate-500">
                    <span class="text-slate-400">threshold:</span>
                    <span class="text-mint">0.72</span>
                  </div>
                  <div class="text-slate-500">
                    <span class="text-slate-400">input:</span> 50,000 posts
                  </div>
                  <div class="text-slate-500">
                    <span class="text-slate-400">output:</span>
                    <span class="text-pain">4,200 relevant</span>
                  </div>
                </div>
              </div>

              <p class="text-slate-400 text-sm flex-1">
                Local embedding model removes spam, off-topic, and low-signal content. Zero cloud
                dependency.
              </p>

              <!-- Stats -->
              <div class="mt-4 pt-4 border-t border-strata-800">
                <div class="flex items-baseline gap-2">
                  <span class="text-3xl font-black text-pain">92%</span>
                  <span class="text-slate-500 text-sm">noise removed</span>
                </div>
              </div>
            </div>

            <!-- Arrow (Mobile) -->
            <div class="lg:hidden flex justify-center my-4">
              <ArrowDown :size="24" class="text-strata-600" />
            </div>
          </div>

          <!-- Stage 3: Cluster -->
          <div class="relative group flex">
            <div
              class="relative bg-strata-900/90 backdrop-blur-sm rounded-2xl border border-strata-700 p-6 hover:border-gold/30 transition-all duration-300 z-10 flex flex-col w-full"
            >
              <!-- Stage Number -->
              <div
                class="absolute -top-3 left-6 px-3 py-1 bg-gold text-strata-950 text-xs font-bold rounded-full"
              >
                STAGE 03
              </div>

              <!-- Icon -->
              <div
                class="w-14 h-14 rounded-xl bg-gold/10 border border-gold/20 flex items-center justify-center mb-5 mt-2"
              >
                <Brain :size="28" class="text-gold" />
              </div>

              <h3 class="text-2xl font-extrabold text-white mb-3">Cluster</h3>

              <!-- Terminal-like display -->
              <div class="bg-strata-950 rounded-lg p-3 font-mono text-xs mb-4 border border-strata-800 h-[140px]">
                <div class="flex items-center gap-2 text-slate-500 mb-2">
                  <span class="text-gold">$</span>
                  <span>ai.cluster()</span>
                </div>
                <div class="space-y-1">
                  <div class="flex items-center gap-2">
                    <span class="w-2 h-2 rounded-full bg-pain"></span>
                    <span class="text-slate-400">Missing Features</span>
                    <span class="text-slate-600 ml-auto">847</span>
                  </div>
                  <div class="flex items-center gap-2">
                    <span class="w-2 h-2 rounded-full bg-gold"></span>
                    <span class="text-slate-400">Pricing Pain</span>
                    <span class="text-slate-600 ml-auto">234</span>
                  </div>
                  <div class="flex items-center gap-2">
                    <span class="w-2 h-2 rounded-full bg-mint"></span>
                    <span class="text-slate-400">UX Issues</span>
                    <span class="text-slate-600 ml-auto">189</span>
                  </div>
                </div>
              </div>

              <p class="text-slate-400 text-sm flex-1">
                GPT-4o-mini groups similar complaints into actionable categories. Roadmap-ready
                insights.
              </p>

              <!-- Stats -->
              <div class="mt-4 pt-4 border-t border-strata-800">
                <div class="flex items-baseline gap-2">
                  <span class="text-3xl font-black text-gold">~50</span>
                  <span class="text-slate-500 text-sm">clusters/project</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Tech Stack Bar -->
      <div class="mt-16 sm:mt-20">
        <div
          class="bg-strata-900/60 backdrop-blur-sm rounded-2xl border border-strata-700/50 p-4 sm:p-6"
        >
          <div class="flex flex-col sm:flex-row items-center justify-between gap-6">
            <p class="text-slate-500 text-sm font-medium">Powered by</p>
            <div class="flex flex-wrap items-center justify-center gap-6 sm:gap-8">
              <!-- OpenAI GPT-5.2 -->
              <div class="flex items-center gap-2.5">
                <svg class="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
                  <path
                    class="text-white"
                    d="M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1686a.071.071 0 0 1 .038.052v5.5826a4.504 4.504 0 0 1-4.4945 4.4944zm-9.6607-4.1254a4.4708 4.4708 0 0 1-.5346-3.0137l.142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1408-1.6464zM2.3408 7.8956a4.485 4.485 0 0 1 2.3655-1.9728V11.6a.7664.7664 0 0 0 .3879.6765l5.8144 3.3543-2.0201 1.1685a.0757.0757 0 0 1-.071 0l-4.8303-2.7865A4.504 4.504 0 0 1 2.3408 7.8956zm16.5963 3.8558L13.1038 8.364 15.1192 7.2a.0757.0757 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 8.1042v-5.6772a.79.79 0 0 0-.4066-.6898zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.7759.7759 0 0 0-.7854 0L9.409 9.2297V6.8974a.0662.0662 0 0 1 .0284-.0615l4.8303-2.7866a4.4992 4.4992 0 0 1 6.6802 4.66zM8.3065 12.863l-2.02-1.1638a.0804.0804 0 0 1-.038-.0567V6.0742a4.4992 4.4992 0 0 1 7.3757-3.4537l-.142.0805L8.704 5.459a.7948.7948 0 0 0-.3927.6813zm1.0976-2.3654l2.602-1.4998 2.6069 1.4998v2.9994l-2.5974 1.4997-2.6099-1.4997Z"
                  />
                </svg>
                <span class="text-slate-400 text-sm font-mono">GPT-5.2</span>
              </div>

              <!-- PyTorch -->
              <div class="flex items-center gap-2.5">
                <svg class="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
                  <path
                    class="text-[#EE4C2C]"
                    d="M12.005 0L4.952 7.053a9.865 9.865 0 000 14.022 9.866 9.866 0 0014.022 0c3.984-3.9 3.986-10.205.085-14.023l-1.744 1.743c2.904 2.905 2.904 7.634 0 10.538s-7.634 2.904-10.538 0-2.904-7.634 0-10.538l4.647-4.646.583-.665V0zm3.568 4.503a1.353 1.353 0 100 2.706 1.353 1.353 0 000-2.706z"
                  />
                </svg>
                <span class="text-slate-400 text-sm font-mono">PyTorch</span>
              </div>

              <!-- Hugging Face (sentence-transformers) -->
              <div class="flex items-center gap-2.5">
                <svg class="w-5 h-5 text-[#FFD21E]" viewBox="0 0 95 88" fill="currentColor">
                  <path d="M47.21 0c-26.077 0-47.21 19.883-47.21 44.416 0 24.532 21.133 43.584 47.21 43.584s47.21-19.052 47.21-43.584C94.42 19.883 73.287 0 47.21 0z" fill="#FFD21E"/>
                  <path d="M29.21 35.416a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zM65.21 35.416a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13z" fill="#1F1F1F"/>
                  <path d="M23.21 28.416c3-5 8.5-8.5 15-8.5M71.21 28.416c-3-5-8.5-8.5-15-8.5" stroke="#1F1F1F" stroke-width="4" stroke-linecap="round" fill="none"/>
                  <path d="M47.21 68.416c-11.046 0-20-6.268-20-14h40c0 7.732-8.954 14-20 14z" fill="#1F1F1F"/>
                  <path d="M47.21 68.416c-8.284 0-15-4.701-15-10.5h30c0 5.799-6.716 10.5-15 10.5z" fill="#FF6F61"/>
                </svg>
                <span class="text-slate-400 text-sm font-mono">sentence-transformers</span>
              </div>

              <!-- PostgreSQL (pgvector) -->
              <div class="flex items-center gap-2.5">
                <svg class="w-5 h-5" viewBox="0 0 128 128">
                  <path d="M93.809 92.112c.785-6.533.55-7.492 5.416-6.433l1.235.108c3.742.17 8.637-.602 11.513-1.938 6.191-2.873 9.861-7.668 3.758-6.409-13.924 2.873-14.881-1.842-14.881-1.842 14.703-21.815 20.849-49.508 15.543-56.287-14.47-18.489-39.517-9.746-39.936-9.52l-.134.025c-2.751-.571-5.83-.912-9.289-.968-6.301-.104-11.082 1.652-14.535 4.41 0 0-44.683-18.409-42.604 23.151.442 8.841 12.672 66.898 27.26 49.362 5.332-6.412 10.484-11.834 10.484-11.834 2.558 1.699 5.622 2.567 8.834 2.255l.249-.212c-.078.796-.044 1.575.099 2.497-3.757 4.199-2.653 4.936-10.166 6.482-7.602 1.566-3.136 4.355-.221 5.084 3.535.884 11.712 2.136 17.238-5.598l-.22.882c1.474 1.18 1.375 8.477 1.583 13.69.208 5.214.558 10.079 1.621 12.948 1.063 2.868 2.317 10.256 12.191 8.14 8.252-1.764 14.561-4.309 15.136-27.985" fill="#336791"/>
                  <path d="M66.509 81.14c-3.757 4.199-2.653 4.936-10.166 6.482-7.602 1.566-3.136 4.355-.221 5.084 3.535.884 11.712 2.136 17.238-5.598l-.22.882c1.474 1.18 2.508 7.584 1.732 13.381-.775 5.796.27 9.441 1.445 12.444 1.176 3.004 2.488 10.205 12.361 8.089 8.252-1.764 12.78-5.678 13.578-19.318.574-9.835.929-8.48 4.567-8.873l1.235.108c3.742.17 8.637-.602 11.513-1.938 6.191-2.873 9.861-7.668 3.758-6.409-13.924 2.873-14.881-1.842-14.881-1.842 14.703-21.815 20.849-49.508 15.543-56.287-14.47-18.489-39.517-9.746-39.936-9.52l-.134.025c-2.751-.571-5.83-.912-9.289-.968-6.301-.104-11.082 1.652-14.535 4.41 0 0-44.683-18.409-42.604 23.151.442 8.841 12.672 66.898 27.26 49.362 5.332-6.412 10.484-11.834 10.484-11.834 2.558 1.699 5.622 2.567 8.834 2.255l.249-.212c-.078.796-.044 1.575.099 2.497" fill="none" stroke="#336791" stroke-width="4.5"/>
                  <path d="M85.601 25.166c-9.281-.109-16.509 1.439-22.088 4.587-5.579 3.149-9.152 7.672-10.779 13.933-1.628 6.262-.907 14.166 2.547 22.461 2.301 5.528 5.477 10.394 9.348 14.427 3.872 4.033 8.354 7.118 13.307 9.18 4.953 2.063 10.272 2.993 15.739 2.74 4.119-.191 7.9-.932 11.27-2.204M38.848 25.532c-.028 4.313 1.042 7.883 3.167 10.663 2.125 2.78 5.142 4.718 8.95 5.765 2.856.785 6.004 1.067 9.395.783M75.902 50.859c-.483-.608-1.157-1.038-1.95-1.244-.793-.206-1.65-.177-2.478.087M50.151 51.246c.602-.512 1.364-.848 2.206-.973.841-.125 1.725-.027 2.558.285" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
                </svg>
                <span class="text-slate-400 text-sm font-mono">pgvector</span>
              </div>

              <!-- Redis -->
              <div class="flex items-center gap-2.5">
                <svg class="w-5 h-5" viewBox="0 0 128 128">
                  <path fill="#912626" d="M121.8 93.1c-6.7 3.5-41.4 17.7-48.8 21.6-7.4 3.9-11.5 3.8-17.3 1S13 98.1 6.3 94.9c-3.3-1.6-5-2.9-5-4.2V78.2s48-10.5 55.8-13.2c7.8-2.8 10.4-2.9 17-.5s46.1 9.5 52.6 11.9v12.5c0 1.3-1.5 2.7-4.9 4.2z"/>
                  <path fill="#C6302B" d="M121.8 80.5C115.1 84 80.4 98.2 73 102.1c-7.4 3.9-11.5 3.8-17.3 1-5.8-2.8-42.7-17.7-49.4-20.9C-.3 78.9-.4 76.8 6 74.3c6.5-2.6 43.2-17 51-19.7 7.8-2.8 10.4-2.9 17-.5 6.6 2.4 41.2 16.5 47.7 18.9 6.6 2.4 6.8 4.5.1 7.5z"/>
                  <path fill="#912626" d="M121.8 72.5c-6.7 3.5-41.4 17.7-48.8 21.6-7.4 3.9-11.5 3.8-17.3 1S13 77.5 6.3 74.3c-3.3-1.6-5-2.9-5-4.2V57.6s48-10.5 55.8-13.2c7.8-2.8 10.4-2.9 17-.5s46.1 9.5 52.6 11.9V68c0 1.3-1.5 2.7-4.9 4.5z"/>
                  <path fill="#C6302B" d="M121.8 59.9c-6.7 3.5-41.4 17.7-48.8 21.6-7.4 3.9-11.5 3.8-17.3 1-5.8-2.8-42.7-17.7-49.4-20.9-6.6-3.3-6.7-5.4-.1-7.9 6.5-2.6 43.2-17 51-19.7 7.8-2.8 10.4-2.9 17-.5 6.6 2.4 41.2 16.5 47.7 18.9 6.6 2.4 6.8 4.5.1 7.5z"/>
                  <path fill="#912626" d="M121.8 51c-6.7 3.5-41.4 17.7-48.8 21.6-7.4 3.9-11.5 3.8-17.3 1S13 56 6.3 52.8c-3.3-1.6-5-2.9-5-4.2V36.1s48-10.5 55.8-13.2c7.8-2.8 10.4-2.9 17-.5s46.1 9.5 52.6 11.9v12.5c0 1.3-1.5 2.7-4.9 4.2z"/>
                  <path fill="#C6302B" d="M121.8 38.3c-6.7 3.5-41.4 17.7-48.8 21.6-7.4 3.9-11.5 3.8-17.3 1S13 43.3 6.3 40.1c-6.6-3.3-6.7-5.4-.1-7.9 6.5-2.6 43.2-17 51-19.7 7.8-2.8 10.4-2.9 17-.5 6.6 2.4 41.2 16.5 47.7 18.9 6.6 2.3 6.8 4.4.1 7.4z"/>
                </svg>
                <span class="text-slate-400 text-sm font-mono">Redis</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
