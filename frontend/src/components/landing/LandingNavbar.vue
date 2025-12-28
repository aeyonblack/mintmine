<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { Github, ChevronRight } from 'lucide-vue-next'
import LogoSvg from '@/assets/logo_mintmine.svg'

defineProps<{
  githubUrl?: string
}>()

const isVisible = ref(true)
const isScrolled = ref(false)
const activeSection = ref('')
let lastScrollY = 0
let ticking = false

const navLinks = [
  { id: 'sources', label: 'Sources', icon: '⛏️' },
  { id: 'pipeline', label: 'Pipeline', icon: '⚡' },
  { id: 'integrations', label: 'Ship', icon: '🚀' },
]

const scrollToSection = (id: string) => {
  const element = document.getElementById(id)
  if (element) {
    const offset = 100
    const elementPosition = element.getBoundingClientRect().top + window.scrollY
    window.scrollTo({
      top: elementPosition - offset,
      behavior: 'smooth'
    })
  }
}

const handleScroll = () => {
  if (!ticking) {
    window.requestAnimationFrame(() => {
      const currentScrollY = window.scrollY

      // Show/hide based on scroll direction
      if (currentScrollY < 50) {
        isVisible.value = true
      } else if (currentScrollY < lastScrollY) {
        isVisible.value = true
      } else if (currentScrollY > lastScrollY && currentScrollY > 100) {
        isVisible.value = false
      }

      // Add background when scrolled
      isScrolled.value = currentScrollY > 20

      // Update active section
      const sections = ['integrations', 'pipeline', 'sources', 'waitlist']
      for (const id of sections) {
        const element = document.getElementById(id)
        if (element) {
          const rect = element.getBoundingClientRect()
          if (rect.top <= 150 && rect.bottom >= 150) {
            activeSection.value = id
            break
          }
        }
      }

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
      class="max-w-5xl mx-auto rounded-2xl transition-all duration-300"
      :class="[
        isScrolled
          ? 'bg-strata-900/95 backdrop-blur-xl shadow-2xl shadow-black/50 border border-strata-700/50'
          : 'bg-strata-900/70 backdrop-blur-md border border-strata-700/30',
      ]"
    >
      <div class="flex justify-between items-center h-14 px-4 sm:px-6">
        <!-- Logo -->
        <a href="/" class="flex items-center gap-2 group flex-shrink-0">
          <img
            :src="LogoSvg"
            alt="MintMine"
            class="h-8 w-auto group-hover:scale-105 transition-transform duration-200"
          />
          <span class="font-extrabold text-lg tracking-tight text-white group-hover:text-mint transition-colors hidden sm:inline">MintMine</span>
        </a>

        <!-- Center Navigation -->
        <div class="flex items-center gap-1">
          <button
            v-for="link in navLinks"
            :key="link.id"
            @click="scrollToSection(link.id)"
            class="group relative px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-200"
            :class="[
              activeSection === link.id
                ? 'text-mint'
                : 'text-slate-400 hover:text-white'
            ]"
          >
            <span class="hidden sm:inline">{{ link.label }}</span>
            <span class="sm:hidden">{{ link.icon }}</span>

            <!-- Active indicator -->
            <span
              v-if="activeSection === link.id"
              class="absolute bottom-0 left-1/2 -translate-x-1/2 w-1 h-1 rounded-full bg-mint"
            ></span>
          </button>
        </div>

        <!-- Right side -->
        <div class="flex items-center gap-2 flex-shrink-0">
          <a
            v-if="githubUrl"
            :href="githubUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-strata-700/50 transition-all duration-200"
            aria-label="GitHub"
          >
            <Github :size="18" />
          </a>

          <!-- CTA Button -->
          <button
            @click="scrollToSection('waitlist')"
            class="group flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-mint hover:bg-mint-glow text-strata-950 text-sm font-bold transition-all duration-200"
          >
            <span class="hidden sm:inline">Get Early Access</span>
            <span class="sm:hidden">Join</span>
            <ChevronRight :size="14" class="group-hover:translate-x-0.5 transition-transform" />
          </button>
        </div>
      </div>
    </div>
  </nav>
</template>
