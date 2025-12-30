<script setup lang="ts">
import WaitlistForm from '@/components/landing/WaitlistForm.vue'
</script>

<template>
  <aside class="mt-16 pt-12 border-t border-strata-800">
    <div class="text-center">
      <p class="text-sm uppercase tracking-widest text-mint/70 font-medium mb-4">
        Join the Waitlist
      </p>

      <h3 class="text-2xl sm:text-3xl font-bold text-white mb-4 font-sans">
        Ready to Stop Guessing<br class="sm:hidden" />
        <span class="text-mint"> What to Build?</span>
      </h3>

      <p class="text-slate-400 mb-8 max-w-md mx-auto">
        Be among the first to mine real user frustrations across Reddit, GitHub, and App Stores.
      </p>

      <div class="max-w-md mx-auto">
        <WaitlistForm />
      </div>
    </div>
  </aside>
</template>
