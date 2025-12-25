<script setup lang="ts">
import { Pickaxe } from 'lucide-vue-next'

defineProps<{
  companyName?: string
  authorName?: string
  authorUrl?: string
}>()

const currentYear = new Date().getFullYear()
</script>

<template>
  <footer class="relative z-10 border-t border-strata-800 bg-strata-950/80 backdrop-blur-sm">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-12">
      <div class="flex flex-col sm:flex-row items-center justify-between gap-4">
        <!-- Logo -->
        <div class="flex items-center gap-2">
          <div
            class="w-7 h-7 bg-gradient-to-br from-mint to-mint-dim rounded-lg flex items-center justify-center text-strata-950"
          >
            <Pickaxe :size="14" stroke-width="2.5" />
          </div>
          <span class="font-semibold text-slate-400">{{ companyName || 'MintMine' }}</span>
        </div>

        <!-- Copyright -->
        <p class="text-slate-500 text-sm text-center">
          &copy; {{ currentYear }} {{ companyName || 'MintMine' }}.
          <template v-if="authorName">
            Built by
            <a
              v-if="authorUrl"
              :href="authorUrl"
              target="_blank"
              rel="noopener noreferrer"
              class="text-slate-400 hover:text-mint transition-colors"
            >
              {{ authorName }}
            </a>
            <span v-else>{{ authorName }}</span>
          </template>
        </p>
      </div>
    </div>
  </footer>
</template>
