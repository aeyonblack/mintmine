<script setup lang="ts">
import { RouterLink } from 'vue-router'
import WaitlistForm from './WaitlistForm.vue'
import { ArrowRight } from 'lucide-vue-next'

defineProps<{
  twitterUrl?: string
  linkedinUrl?: string
  githubUrl?: string
}>()

const currentYear = new Date().getFullYear()

const scrollToTop = () => {
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
</script>

<template>
  <footer class="relative z-10 border-t border-strata-800 bg-strata-950 overflow-hidden">
    <!-- Main Footer Content -->
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-16 sm:pt-20 pb-8">
      <!-- Top Section: CTA + Links -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-16 mb-16">
        <!-- Left: Waitlist CTA -->
        <div class="space-y-6">
          <div>
            <h2 class="text-3xl sm:text-4xl font-black text-white mb-3">
              Ready to Find Your Next
              <span class="text-transparent bg-clip-text bg-gradient-to-r from-mint to-mint-glow">
                Big Idea?
              </span>
            </h2>
            <p class="text-slate-400 text-lg">
              Join the waitlist and be the first to access MintMine.
            </p>
          </div>
          <WaitlistForm />
        </div>

        <!-- Right: Link Columns -->
        <div class="grid grid-cols-2 gap-8 sm:gap-12 lg:justify-end">
          <!-- Connect Column -->
          <div>
            <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-4">Connect</h3>
            <ul class="space-y-3">
              <li>
                <a
                  v-if="twitterUrl"
                  :href="twitterUrl"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="text-slate-400 hover:text-mint transition-colors flex items-center gap-2 group"
                >
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    width="16"
                    height="16"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    class="group-hover:scale-110 transition-transform"
                  >
                    <path d="M4 4l11.733 16h4.267l-11.733 -16z" />
                    <path d="M4 20l6.768 -6.768m2.46 -2.46l6.772 -6.772" />
                  </svg>
                  Twitter / X
                </a>
              </li>
              <li>
                <a
                  v-if="linkedinUrl"
                  :href="linkedinUrl"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="text-slate-400 hover:text-mint transition-colors flex items-center gap-2 group"
                >
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    width="16"
                    height="16"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    class="group-hover:scale-110 transition-transform"
                  >
                    <path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z" />
                    <rect width="4" height="12" x="2" y="9" />
                    <circle cx="4" cy="4" r="2" />
                  </svg>
                  LinkedIn
                </a>
              </li>
              <li>
                <a
                  v-if="githubUrl"
                  :href="githubUrl"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="text-slate-400 hover:text-mint transition-colors flex items-center gap-2 group"
                >
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    width="16"
                    height="16"
                    viewBox="0 0 24 24"
                    fill="currentColor"
                    class="group-hover:scale-110 transition-transform"
                  >
                    <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                  </svg>
                  GitHub
                </a>
              </li>
              <li>
                <a
                  href="mailto:hi@mintmine.dev"
                  class="text-slate-400 hover:text-mint transition-colors flex items-center gap-2 group"
                >
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    width="16"
                    height="16"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    class="group-hover:scale-110 transition-transform"
                  >
                    <rect width="20" height="16" x="2" y="4" rx="2" />
                    <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7" />
                  </svg>
                  Email
                </a>
              </li>
            </ul>
          </div>

          <!-- Legal Column -->
          <div>
            <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-4">Legal</h3>
            <ul class="space-y-3">
              <li>
                <RouterLink
                  to="/privacy"
                  class="text-slate-400 hover:text-mint transition-colors flex items-center gap-1 group"
                >
                  Privacy Policy
                  <ArrowRight :size="12" class="opacity-0 -translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition-all" />
                </RouterLink>
              </li>
              <li>
                <RouterLink
                  to="/terms"
                  class="text-slate-400 hover:text-mint transition-colors flex items-center gap-1 group"
                >
                  Terms of Service
                  <ArrowRight :size="12" class="opacity-0 -translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition-all" />
                </RouterLink>
              </li>
              <li>
                <RouterLink
                  to="/refund"
                  class="text-slate-400 hover:text-mint transition-colors flex items-center gap-1 group"
                >
                  Refund Policy
                  <ArrowRight :size="12" class="opacity-0 -translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition-all" />
                </RouterLink>
              </li>
            </ul>
          </div>
        </div>
      </div>

      <!-- Divider -->
      <div class="border-t border-strata-800 mb-8"></div>

      <!-- Bottom Bar: Copyright -->
      <div class="flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-slate-500">
        <p>&copy; {{ currentYear }} MintMine. All rights reserved.</p>
        <button
          @click="scrollToTop"
          class="text-slate-500 hover:text-mint transition-colors flex items-center gap-1"
        >
          Back to top
          <svg
            xmlns="http://www.w3.org/2000/svg"
            width="14"
            height="14"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="m18 15-6-6-6 6"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- Giant MintMine Wordmark -->
    <div class="relative h-40 sm:h-52 md:h-64 lg:h-80 xl:h-96 overflow-hidden select-none pointer-events-none">
      <!-- Gradient Fade Overlay -->
      <div class="absolute inset-0 bg-gradient-to-b from-strata-950 via-strata-950/50 to-transparent z-10"></div>

      <!-- Wordmark -->
      <div class="absolute inset-x-0 -bottom-2 sm:-bottom-4 md:-bottom-6 lg:-bottom-8 flex items-end justify-center">
        <span
          class="text-[8rem] sm:text-[11rem] md:text-[14rem] lg:text-[18rem] xl:text-[22rem] font-black tracking-tighter text-strata-800 whitespace-nowrap"
          style="line-height: 0.75;"
        >
          mintmine
        </span>
      </div>
    </div>
  </footer>
</template>
