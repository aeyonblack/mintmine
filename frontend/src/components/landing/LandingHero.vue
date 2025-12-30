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
    <!-- Hexagon Honeycomb Pattern -->
    <div class="absolute inset-0 opacity-[0.055] pointer-events-none">
      <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <pattern
            id="hero-hexagons"
            width="56"
            height="100"
            patternUnits="userSpaceOnUse"
            patternTransform="scale(1)"
          >
            <path
              d="M28 66L0 50L0 16L28 0L56 16L56 50L28 66L28 100"
              fill="none"
              stroke="#00DC82"
              stroke-width="0.5"
            />
            <path
              d="M28 0L28 34L0 50L0 84L28 100L56 84L56 50L28 34"
              fill="none"
              stroke="#00DC82"
              stroke-width="0.5"
            />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#hero-hexagons)" />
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
        <span
          class="text-transparent bg-clip-text bg-gradient-to-r from-mint via-mint-glow to-teal-300"
        >
          Instantly Validate Your
          <br class="hidden sm:block" />
          <TypewriterText
            :words="mintWords"
            :typing-speed="50"
            :deleting-speed="60"
            :pause-duration="2000"
          />
        </span>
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
