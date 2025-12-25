<script setup lang="ts">
import WaitlistForm from './WaitlistForm.vue'
import TypewriterText from '../shared/TypewriterText.vue'

const mintWords = ['Product.', 'Feature.', 'Startup.', 'Idea.']
</script>

<template>
  <section id="waitlist" class="relative pt-32 pb-16 sm:pt-40 sm:pb-24 px-4 sm:px-6 lg:px-8">
    <div class="max-w-4xl mx-auto text-center">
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
        Mine the Internet.
        <br class="hidden sm:block" />
        <span
          class="text-transparent bg-clip-text bg-gradient-to-r from-mint via-mint-glow to-teal-300"
        >
          Mint Your
          <TypewriterText
            :words="mintWords"
            :typing-speed="100"
            :deleting-speed="80"
            :pause-duration="2000"
          />
        </span>
      </h1>

      <!-- Subheadline -->
      <p
        class="text-lg sm:text-xl text-slate-400 mb-10 max-w-2xl mx-auto leading-relaxed animate-fade-up"
        style="animation-delay: 200ms"
      >
        The IDE for Market Research. We scan Reddit, GitHub, and App Stores to find the
        <span class="text-pain font-semibold">bugs</span>,
        <span class="text-gold font-semibold">pricing complaints</span>, and
        <span class="text-mint font-semibold">missing features</span>
        your competitors are ignoring.
      </p>

      <!-- Waitlist Form -->
      <div class="flex justify-center animate-fade-up" style="animation-delay: 300ms">
        <WaitlistForm />
      </div>
    </div>
  </section>
</template>
