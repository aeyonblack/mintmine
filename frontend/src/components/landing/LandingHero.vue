<script setup lang="ts">
import WaitlistForm from './WaitlistForm.vue'
import TypewriterText from '../shared/TypewriterText.vue'

const mintWords = ['Product Fit.', 'Core Feature.', 'Pricing Model.', 'SaaS Idea.', 'User Demand.']
</script>

<template>
  <section
    id="waitlist"
    class="relative pt-32 pb-16 sm:pt-40 sm:pb-24 px-4 sm:px-6 lg:px-8 overflow-hidden"
  >
    <!-- Honeycomb Pattern -->
    <div class="absolute inset-0 opacity-[0.1] pointer-events-none">
      <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <pattern id="hero-honeycomb" width="56" height="48.5" patternUnits="userSpaceOnUse">
            <!-- First hexagon -->
            <path
              d="M28 1 L41 9 L41 24 L28 32 L15 24 L15 9 Z"
              fill="none"
              stroke="#A3E635"
              stroke-width="0.5"
            />
            <!-- Second hexagon (offset) -->
            <path
              d="M0 25 L13 33 L13 48 L0 56 L-13 48 L-13 33 Z"
              fill="none"
              stroke="#A3E635"
              stroke-width="0.5"
            />
            <!-- Third hexagon (offset, right side) -->
            <path
              d="M56 25 L69 33 L69 48 L56 56 L43 48 L43 33 Z"
              fill="none"
              stroke="#A3E635"
              stroke-width="0.5"
            />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#hero-honeycomb)" />
      </svg>
    </div>

    <div class="relative max-w-4xl mx-auto text-center">
      <!-- Status Badge -->
      <div
        class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-strata-800/80 border border-strata-700 text-sm font-medium text-mint-glow mb-8 backdrop-blur-sm animate-fade-up"
      >
        <span class="relative flex h-2 w-2">
          <span
            class="animate-ping absolute inline-flex h-full w-full rounded-full bg-mint opacity-75"
          ></span>
          <span class="relative inline-flex rounded-full h-2 w-2 bg-mint"></span>
        </span>
        Accepting Early Access Users
      </div>

      <!-- Headline -->
      <h1
        class="text-4xl sm:text-5xl md:text-6xl lg:text-7xl font-black text-white tracking-tight mb-6 leading-[1.1] animate-fade-up"
        style="animation-delay: 100ms"
      >
        Don't Just Guess
        <br class="hidden sm:block" />

        <span class="gradient-text">Instantly Validate Your</span>
        <br class="hidden sm:block" />
        <TypewriterText :words="mintWords" :duration="3500" />
      </h1>

      <!-- Subheadline -->
      <p
        class="text-lg sm:text-xl text-slate-300 mb-10 max-w-2xl mx-auto leading-relaxed animate-fade-up"
        style="animation-delay: 200ms"
      >
        Stop guessing what to build next. Identify the exact problems users are actively trying to
        pay to solve right now.
      </p>

      <!-- Waitlist Form -->
      <div class="flex justify-center animate-fade-up" style="animation-delay: 300ms">
        <WaitlistForm />
      </div>
    </div>
  </section>
</template>
