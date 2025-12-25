<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { Pickaxe, Github } from 'lucide-vue-next'

defineProps<{
  githubUrl?: string
}>()

const isVisible = ref(true)
const isScrolled = ref(false)
let lastScrollY = 0
let ticking = false

const handleScroll = () => {
  if (!ticking) {
    window.requestAnimationFrame(() => {
      const currentScrollY = window.scrollY

      // Show/hide based on scroll direction
      if (currentScrollY < 50) {
        // Always show at top of page
        isVisible.value = true
      } else if (currentScrollY < lastScrollY) {
        // Scrolling up - show navbar
        isVisible.value = true
      } else if (currentScrollY > lastScrollY && currentScrollY > 100) {
        // Scrolling down and past threshold - hide navbar
        isVisible.value = false
      }

      // Add background when scrolled
      isScrolled.value = currentScrollY > 20

      lastScrollY = currentScrollY
      ticking = false
    })
    ticking = true
  }
}

onMounted(() => {
  window.addEventListener('scroll', handleScroll, { passive: true })
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
})
</script>

<template>
  <nav
    class="fixed top-0 left-0 right-0 z-50 transition-all duration-300 ease-out px-4 sm:px-6 lg:px-8 pt-4"
    :class="[
      isVisible ? 'translate-y-0 opacity-100' : '-translate-y-full opacity-0',
    ]"
  >
    <div
      class="max-w-4xl mx-auto rounded-full transition-all duration-300"
      :class="[
        isScrolled
          ? 'bg-strata-900/80 backdrop-blur-xl shadow-lg shadow-black/20 border border-strata-700/50'
          : 'bg-strata-900/40 backdrop-blur-sm border border-transparent',
      ]"
    >
      <div class="flex justify-between items-center h-14 px-4 sm:px-6">
        <!-- Logo -->
        <a href="/" class="flex items-center gap-2.5 group">
          <div
            class="w-8 h-8 bg-gradient-to-br from-mint to-mint-dim rounded-lg flex items-center justify-center text-strata-950 shadow-lg shadow-mint/20 group-hover:shadow-mint/40 transition-shadow"
          >
            <Pickaxe :size="16" stroke-width="2.5" />
          </div>
          <span class="font-bold text-lg tracking-tight text-white">MintMine</span>
        </a>

        <!-- Right side -->
        <div class="flex items-center gap-2">
          <a
            v-if="githubUrl"
            :href="githubUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="p-2 rounded-full text-slate-400 hover:text-white hover:bg-strata-800/50 transition-all"
            aria-label="GitHub"
          >
            <Github :size="18" />
          </a>

          <!-- CTA Button -->
          <a
            href="#waitlist"
            class="hidden sm:flex items-center gap-1.5 px-4 py-2 rounded-full bg-gradient-to-r from-mint to-mint-glow text-strata-950 text-sm font-semibold hover:shadow-lg hover:shadow-mint/30 transition-all hover:scale-105 active:scale-95"
          >
            Get Access
          </a>
        </div>
      </div>
    </div>
  </nav>
</template>
