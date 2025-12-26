<script setup lang="ts">
import { ArrowRight, Zap } from 'lucide-vue-next'
</script>

<template>
  <section class="relative px-4 sm:px-6 lg:px-8 py-20 sm:py-28 overflow-hidden">
    <!-- Background -->
    <div
      class="absolute inset-0 bg-gradient-to-b from-transparent via-mint/5 to-transparent pointer-events-none"
    ></div>

    <div class="relative max-w-5xl mx-auto">
      <!-- Section Header -->
      <div class="text-center mb-12 sm:mb-16">
        <div
          class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-strata-800/80 border border-strata-700 text-xs font-medium text-mint mb-6"
        >
          <Zap :size="12" />
          <span>Close the Loop</span>
        </div>

        <h2 class="text-3xl sm:text-4xl md:text-5xl font-black text-white mb-5 tracking-tight">
          From Pain Point to
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-mint to-mint-glow">
            Pull Request
          </span>
        </h2>
        <p class="text-slate-400 text-lg sm:text-xl max-w-2xl mx-auto leading-relaxed">
          One click to turn user complaints into actionable issues on your roadmap.
        </p>
      </div>

      <!-- Integration Flow -->
      <div
        class="relative bg-strata-900/80 backdrop-blur-sm rounded-3xl border border-strata-700/50 p-6 sm:p-10 overflow-hidden"
      >
        <!-- Glow effect -->
        <div
          class="absolute top-0 right-0 w-96 h-96 bg-mint/10 rounded-full blur-[100px] pointer-events-none"
        ></div>

        <div class="relative flex flex-col lg:flex-row items-center gap-8 lg:gap-12">
          <!-- Left: MintMine Finding -->
          <div class="flex-1 w-full">
            <p class="text-xs font-medium text-slate-500 uppercase tracking-wider mb-3">
              MintMine Finding
            </p>
            <div class="bg-strata-950/80 rounded-xl border border-strata-700 p-4">
              <div class="flex items-start gap-3">
                <div class="w-2 h-2 rounded-full bg-pain mt-2 flex-shrink-0"></div>
                <div class="flex-1 min-w-0">
                  <p class="text-white font-semibold mb-1">Missing Dark Mode</p>
                  <p class="text-slate-400 text-sm mb-3">
                    23 complaints across Reddit, App Store, and GitHub Issues
                  </p>
                  <div class="flex flex-wrap gap-2">
                    <span
                      class="px-2 py-1 rounded-md bg-strata-800 text-xs text-slate-400 border border-strata-700"
                    >
                      High Impact
                    </span>
                    <span
                      class="px-2 py-1 rounded-md bg-strata-800 text-xs text-slate-400 border border-strata-700"
                    >
                      UX
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Arrow -->
          <div class="flex-shrink-0">
            <div
              class="w-14 h-14 rounded-full bg-mint/20 border border-mint/30 flex items-center justify-center"
            >
              <ArrowRight :size="24" class="text-mint" />
            </div>
          </div>

          <!-- Right: GitHub/GitLab Issue -->
          <div class="flex-1 w-full">
            <p class="text-xs font-medium text-slate-500 uppercase tracking-wider mb-3">
              Created Issue
            </p>
            <div class="bg-[#0d1117] rounded-xl border border-[#30363d] p-4">
              <div class="flex items-start gap-3">
                <svg class="w-5 h-5 text-[#3fb950] mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 16 16">
                  <path
                    d="M8 9.5a1.5 1.5 0 100-3 1.5 1.5 0 000 3z M8 0a8 8 0 100 16A8 8 0 008 0zM1.5 8a6.5 6.5 0 1113 0 6.5 6.5 0 01-13 0z"
                  />
                </svg>
                <div class="flex-1 min-w-0">
                  <p class="text-[#58a6ff] font-semibold mb-1 text-sm">
                    [Feature] Add dark mode support
                  </p>
                  <p class="text-[#8b949e] text-xs mb-3 line-clamp-2">
                    Based on user feedback from multiple sources, dark mode is highly requested...
                  </p>
                  <div class="flex flex-wrap gap-2">
                    <span
                      class="px-2 py-0.5 rounded-full text-[10px] font-medium bg-[#238636]/20 text-[#3fb950] border border-[#238636]/40"
                    >
                      enhancement
                    </span>
                    <span
                      class="px-2 py-0.5 rounded-full text-[10px] font-medium bg-[#a371f7]/20 text-[#a371f7] border border-[#a371f7]/40"
                    >
                      user-requested
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Supported Platforms -->
        <div class="relative mt-10 pt-8 border-t border-strata-700/50">
          <p class="text-center text-sm text-slate-500 mb-6">Integrates with your workflow</p>
          <div class="flex flex-wrap items-center justify-center gap-8 sm:gap-12">
            <!-- GitHub -->
            <div class="flex items-center gap-3 group">
              <div
                class="w-12 h-12 rounded-xl bg-[#24292e] flex items-center justify-center shadow-lg group-hover:scale-105 transition-transform"
              >
                <svg viewBox="0 0 24 24" class="w-7 h-7 text-white" fill="currentColor">
                  <path
                    d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"
                  />
                </svg>
              </div>
              <div>
                <p class="text-white font-semibold">GitHub</p>
                <p class="text-slate-500 text-xs">Issues & Projects</p>
              </div>
            </div>

            <!-- GitLab -->
            <div class="flex items-center gap-3 group">
              <div
                class="w-12 h-12 rounded-xl bg-[#FC6D26] flex items-center justify-center shadow-lg group-hover:scale-105 transition-transform"
              >
                <svg viewBox="0 0 24 24" class="w-7 h-7 text-white" fill="currentColor">
                  <path
                    d="M23.955 13.587l-1.342-4.135-2.664-8.189a.455.455 0 00-.867 0L16.418 9.45H7.582L4.918 1.263a.455.455 0 00-.867 0L1.386 9.452.044 13.587a.924.924 0 00.331 1.023L12 23.054l11.625-8.443a.92.92 0 00.33-1.024"
                  />
                </svg>
              </div>
              <div>
                <p class="text-white font-semibold">GitLab</p>
                <p class="text-slate-500 text-xs">Issues & Boards</p>
              </div>
            </div>

            <!-- Jira (Coming Soon) -->
            <div class="flex items-center gap-3 opacity-50 group">
              <div
                class="w-12 h-12 rounded-xl bg-[#0052CC] flex items-center justify-center shadow-lg"
              >
                <svg viewBox="0 0 24 24" class="w-6 h-6 text-white" fill="currentColor">
                  <path
                    d="M11.571 11.513H0a5.218 5.218 0 005.232 5.215h2.13v2.057A5.215 5.215 0 0012.575 24V12.518a1.005 1.005 0 00-1.005-1.005zm5.723-5.756H5.736a5.215 5.215 0 005.215 5.214h2.129v2.058a5.218 5.218 0 005.215 5.214V6.758a1.001 1.001 0 00-1.001-1.001zM23.013 0H11.455a5.215 5.215 0 005.215 5.215h2.129v2.057A5.215 5.215 0 0024 12.483V1.005A1.005 1.005 0 0023.013 0z"
                  />
                </svg>
              </div>
              <div>
                <p class="text-slate-400 font-semibold">Jira</p>
                <p class="text-slate-600 text-xs">Coming Soon</p>
              </div>
            </div>

            <!-- Linear (Coming Soon) -->
            <div class="flex items-center gap-3 opacity-50 group">
              <div
                class="w-12 h-12 rounded-xl bg-[#5E6AD2] flex items-center justify-center shadow-lg"
              >
                <svg viewBox="0 0 24 24" class="w-6 h-6 text-white" fill="currentColor">
                  <path
                    d="M2.997 11.997A9.003 9.003 0 0112 3v9l6.364 6.364a9.003 9.003 0 01-15.367-6.367z"
                  />
                  <path d="M12 3a9 9 0 019 9h-9V3z" />
                </svg>
              </div>
              <div>
                <p class="text-slate-400 font-semibold">Linear</p>
                <p class="text-slate-600 text-xs">Coming Soon</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Bottom Text -->
      <p class="text-center text-slate-500 text-sm mt-8">
        Issues include source links, user quotes, and AI-generated summaries.
        <span class="text-mint">Full context for your team.</span>
      </p>
    </div>
  </section>
</template>
