<script setup lang="ts">
import { onMounted } from 'vue'
import LandingNavbar from '@/components/landing/LandingNavbar.vue'
import LandingHero from '@/components/landing/LandingHero.vue'
import AppPreview from '@/components/landing/AppPreview.vue'
import DataSourcesSection from '@/components/landing/DataSourcesSection.vue'
import FeaturesSection from '@/components/landing/FeaturesSection.vue'
import IntegrationsSection from '@/components/landing/IntegrationsSection.vue'
import PricingSection from '@/components/landing/PricingSection.vue'
import LandingFooter from '@/components/landing/LandingFooter.vue'
import BackgroundArt from '@/components/landing/BackgroundArt.vue'

// Force Dark Mode for the Landing Page
onMounted(() => {
  document.documentElement.classList.add('dark')
})
</script>

<template>
  <div
    class="min-h-screen bg-strata-950 text-slate-200 selection:bg-mint selection:text-strata-950 font-sans antialiased"
  >
    <!-- Background Art & Effects -->
    <BackgroundArt />

    <!-- Navigation -->
    <LandingNavbar
      github-url="https://github.com/aeyonblack/mintmine-community/tree/master?tab=readme-ov-file"
    />

    <!-- Main Content -->
    <main class="relative z-10">
      <!-- Hero Section with Waitlist -->
      <LandingHero />

      <!-- App Preview / Product Demo -->
      <AppPreview />

      <!-- Data Sources Section -->
      <DataSourcesSection />

      <!-- Features Section -->
      <FeaturesSection />

      <!-- Integrations Section -->
      <IntegrationsSection />

      <!-- Pricing Section -->
      <PricingSection />
    </main>

    <!-- Footer -->
    <LandingFooter
      twitter-url="https://x.com/tanya_masvita"
      linkedin-url="https://www.linkedin.com/in/tanya-masvita/"
      github-url="https://github.com/aeyonblack/mintmine-community"
    />
  </div>
</template>

<style>
/* Ensure smooth scrolling */
html {
  scroll-behavior: smooth;
}
</style>
