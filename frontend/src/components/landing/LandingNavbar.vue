<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { RouterLink } from 'vue-router'
import {
  ChevronRight,
  ChevronDown,
  Database,
  Workflow,
  Rocket,
  BookOpen,
  Zap,
  Gem,
} from 'lucide-vue-next'
import LogoSvg from '@/assets/logo_mintmine.svg'

const isVisible = ref(true)
const isScrolled = ref(false)
const isCollapsed = ref(false)
const activeSection = ref('')
const featuresOpen = ref(false)
let lastScrollY = 0
let ticking = false

const featureLinks = [
  { id: 'sources', label: 'Data Sources', description: '6+ platforms', icon: Database },
  { id: 'pipeline', label: 'AI Pipeline', description: 'Ingest, filter & cluster', icon: Workflow },
  { id: 'integrations', label: 'Integrations', description: 'Ship to your tools', icon: Rocket },
]

const scrollToSection = (id: string) => {
  featuresOpen.value = false
  const element = document.getElementById(id)
  if (element) {
    const offset = 100
    const elementPosition = element.getBoundingClientRect().top + window.scrollY
    window.scrollTo({
      top: elementPosition - offset,
      behavior: 'smooth',
    })
  }
}

const handleScroll = () => {
  if (!ticking) {
    window.requestAnimationFrame(() => {
      const currentScrollY = window.scrollY

      // Navbar is always visible
      isVisible.value = true

      // Collapse when scrolling down, expand when scrolling up
      if (currentScrollY > lastScrollY && currentScrollY > 100) {
        // Scrolling down - collapse navbar
        isCollapsed.value = true
        featuresOpen.value = false
      } else if (currentScrollY < lastScrollY) {
        // Scrolling up - expand navbar
        isCollapsed.value = false
      }

      // Also expand if near top of page
      if (currentScrollY < 50) {
        isCollapsed.value = false
      }

      // Add background when scrolled
      isScrolled.value = currentScrollY > 20

      // Update active section
      const sections = ['pricing', 'integrations', 'pipeline', 'sources', 'waitlist']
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

const handleClickOutside = (e: MouseEvent) => {
  const target = e.target as HTMLElement
  if (!target.closest('.features-dropdown')) {
    featuresOpen.value = false
  }
}

onMounted(() => {
  window.addEventListener('scroll', handleScroll, { passive: true })
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
  document.removeEventListener('click', handleClickOutside)
})
</script>

<template>
  <nav
    class="fixed top-0 left-0 right-0 z-50 transition-all duration-300 ease-out px-4 sm:px-6 lg:px-8 pt-4"
    :class="[isVisible ? 'translate-y-0 opacity-100' : '-translate-y-full opacity-0']"
  >
    <div
      class="mx-auto rounded-2xl transition-all duration-700 ease-[cubic-bezier(0.4,0,0.2,1)]"
      :class="[
        isScrolled
          ? 'bg-strata-900/95 backdrop-blur-xl shadow-2xl shadow-black/50 border border-strata-700/50'
          : 'bg-strata-900/70 backdrop-blur-md border border-strata-700/30',
        isCollapsed ? 'max-w-md' : 'max-w-5xl',
      ]"
    >
      <div
        class="flex justify-between items-center h-14 px-4 sm:px-6 transition-all duration-700 ease-[cubic-bezier(0.4,0,0.2,1)]"
      >
        <!-- Logo -->
        <a href="/" class="flex items-center gap-2 group flex-shrink-0">
          <img
            :src="LogoSvg"
            alt="MintMine"
            class="h-6 w-auto group-hover:scale-105 transition-transform duration-200"
          />
          <span
            class="font-extrabold text-lg tracking-tight text-white group-hover:text-mint hidden sm:inline overflow-hidden whitespace-nowrap transition-all duration-500 ease-[cubic-bezier(0.4,0,0.2,1)]"
            :class="[isCollapsed ? 'max-w-0 opacity-0' : 'max-w-[100px] opacity-100']"
          >MintMine</span>
        </a>

        <!-- Center Navigation -->
        <div class="flex items-center gap-1">
          <!-- Features Dropdown -->
          <div class="relative features-dropdown">
            <button
              @click.stop="featuresOpen = !featuresOpen"
              class="group relative px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 flex items-center gap-1"
              :class="[
                ['sources', 'pipeline', 'integrations'].includes(activeSection)
                  ? 'text-mint'
                  : 'text-slate-400 hover:text-white',
              ]"
            >
              <Zap :size="14" class="sm:hidden" />
              <span class="hidden sm:inline">Features</span>
              <ChevronDown
                :size="14"
                class="transition-transform duration-200"
                :class="featuresOpen ? 'rotate-180' : ''"
              />
            </button>

            <!-- Dropdown Menu -->
            <Transition
              enter-active-class="transition duration-200 ease-out"
              enter-from-class="opacity-0 -translate-y-2"
              enter-to-class="opacity-100 translate-y-0"
              leave-active-class="transition duration-150 ease-in"
              leave-from-class="opacity-100 translate-y-0"
              leave-to-class="opacity-0 -translate-y-2"
            >
              <div
                v-if="featuresOpen"
                class="absolute top-full left-1/2 -translate-x-1/2 mt-2 w-64 rounded-xl bg-strata-900 border border-strata-700 shadow-2xl shadow-black/50 overflow-hidden"
              >
                <div class="p-2">
                  <button
                    v-for="link in featureLinks"
                    :key="link.id"
                    @click="scrollToSection(link.id)"
                    class="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left transition-all duration-150 group/item"
                    :class="[
                      activeSection === link.id
                        ? 'bg-mint/10 text-mint'
                        : 'text-slate-300 hover:bg-strata-800 hover:text-white',
                    ]"
                  >
                    <div
                      class="w-9 h-9 rounded-lg flex items-center justify-center transition-colors"
                      :class="[
                        activeSection === link.id
                          ? 'bg-mint/20'
                          : 'bg-strata-800 group-hover/item:bg-strata-700',
                      ]"
                    >
                      <component
                        :is="link.icon"
                        :size="18"
                        :class="
                          activeSection === link.id
                            ? 'text-mint'
                            : 'text-slate-400 group-hover/item:text-white'
                        "
                      />
                    </div>
                    <div>
                      <p class="font-semibold text-sm">{{ link.label }}</p>
                      <p class="text-xs text-slate-500">{{ link.description }}</p>
                    </div>
                  </button>
                </div>
              </div>
            </Transition>
          </div>

          <!-- Pricing Link -->
          <button
            @click="scrollToSection('pricing')"
            class="group relative px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-200"
            :class="[activeSection === 'pricing' ? 'text-mint' : 'text-slate-400 hover:text-white']"
          >
            <Gem :size="14" class="sm:hidden" />
            <span class="hidden sm:inline">Pricing</span>

            <!-- Active indicator -->
            <span
              v-if="activeSection === 'pricing'"
              class="absolute bottom-0 left-1/2 -translate-x-1/2 w-1 h-1 rounded-full bg-mint"
            ></span>
          </button>

          <!-- Blog Link -->
          <RouterLink
            to="/blog"
            class="group relative px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 text-slate-400 hover:text-white flex items-center gap-1.5"
          >
            <BookOpen :size="14" />
            <span class="hidden sm:inline">Blog</span>
          </RouterLink>
        </div>

        <!-- Right side -->
        <div class="flex items-center gap-2 flex-shrink-0 overflow-hidden">
          <!-- CTA Button - Hidden when collapsed -->
          <button
            @click="scrollToSection('waitlist')"
            class="group flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-mint hover:bg-mint-glow text-strata-950 text-sm font-bold transition-all duration-500 ease-[cubic-bezier(0.4,0,0.2,1)] whitespace-nowrap"
            :class="[isCollapsed ? 'max-w-0 opacity-0 px-0 overflow-hidden' : 'max-w-[200px] opacity-100']"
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
