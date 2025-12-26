<script setup lang="ts">
import { Pickaxe } from 'lucide-vue-next'

defineProps<{
  companyName?: string
  twitterUrl?: string
  linkedinUrl?: string
}>()

const currentYear = new Date().getFullYear()
</script>

<template>
  <footer class="relative z-10 border-t border-strata-800 bg-strata-950/80 backdrop-blur-sm">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-12">
      <div class="flex flex-col sm:flex-row items-center justify-between gap-6">
        <!-- Logo & Copyright -->
        <div class="flex items-center gap-4">
          <div class="flex items-center gap-2">
            <div
              class="w-7 h-7 bg-gradient-to-br from-mint to-mint-dim rounded-lg flex items-center justify-center text-strata-950"
            >
              <Pickaxe :size="14" stroke-width="2.5" />
            </div>
            <span class="font-semibold text-slate-400">{{ companyName || 'MintMine' }}</span>
          </div>
          <span class="text-slate-600">·</span>
          <p class="text-slate-500 text-sm">
            &copy; {{ currentYear }}
          </p>
        </div>

        <!-- Social Links -->
        <div class="flex items-center gap-3">
          <a
            v-if="twitterUrl"
            :href="twitterUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-strata-800 transition-all"
            aria-label="X (Twitter)"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="18"
              height="18"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <path d="M4 4l11.733 16h4.267l-11.733 -16z" />
              <path d="M4 20l6.768 -6.768m2.46 -2.46l6.772 -6.772" />
            </svg>
          </a>
          <a
            v-if="linkedinUrl"
            :href="linkedinUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-strata-800 transition-all"
            aria-label="LinkedIn"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="18"
              height="18"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z" />
              <rect width="4" height="12" x="2" y="9" />
              <circle cx="4" cy="4" r="2" />
            </svg>
          </a>
        </div>
      </div>
    </div>
  </footer>
</template>
