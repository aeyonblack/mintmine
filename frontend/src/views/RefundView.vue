<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { ArrowLeft } from 'lucide-vue-next'

onMounted(() => {
  document.documentElement.classList.add('dark')
})

const lastUpdated = 'December 28, 2025'
</script>

<template>
  <div class="min-h-screen bg-strata-950 text-slate-200">
    <!-- Header -->
    <header class="border-b border-strata-800">
      <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <RouterLink
          to="/"
          class="inline-flex items-center gap-2 text-slate-400 hover:text-mint transition-colors"
        >
          <ArrowLeft :size="18" />
          Back to Home
        </RouterLink>
      </div>
    </header>

    <!-- Content -->
    <main class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 sm:py-16">
      <article class="prose prose-invert prose-slate max-w-none">
        <h1 class="text-4xl sm:text-5xl font-black text-white mb-4">Refund Policy</h1>
        <p class="text-slate-400 text-lg mb-12">Last updated: {{ lastUpdated }}</p>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">Our Commitment</h2>
          <p class="text-slate-300 leading-relaxed">
            We want you to be completely satisfied with MintMine. If you're not happy with your
            purchase, we offer a straightforward refund policy.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">14-Day Money-Back Guarantee</h2>
          <p class="text-slate-300 leading-relaxed">
            All paid subscriptions come with a
            <strong class="text-white">14-day money-back guarantee</strong>. If you're not satisfied
            with MintMine within the first 14 days of your subscription, contact us for a full
            refund — no questions asked.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">How to Request a Refund</h2>
          <p class="text-slate-300 leading-relaxed mb-4">To request a refund:</p>
          <ol class="list-decimal list-inside text-slate-300 space-y-2">
            <li>
              Email us at
              <a href="mailto:hi@mintmine.dev" class="text-mint hover:underline">hi@mintmine.dev</a>
            </li>
            <li>Include your account email and reason for the refund (optional)</li>
            <li>We'll process your refund within 5-7 business days</li>
          </ol>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">After 14 Days</h2>
          <p class="text-slate-300 leading-relaxed">
            After the 14-day period, we do not offer refunds for the current billing cycle. However,
            you can cancel your subscription at any time to prevent future charges. Your access will
            continue until the end of your current billing period.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">Exceptions</h2>
          <p class="text-slate-300 leading-relaxed mb-4">
            Refunds may be granted outside the 14-day window in cases of:
          </p>
          <ul class="list-disc list-inside text-slate-300 space-y-2">
            <li>Duplicate charges or billing errors</li>
            <li>Service unavailability for extended periods</li>
            <li>Significant feature changes that affect your use case</li>
          </ul>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">Cancellation</h2>
          <p class="text-slate-300 leading-relaxed">
            You can cancel your subscription at any time from your account dashboard or by
            contacting us. Cancellation takes effect at the end of your current billing period.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">Contact Us</h2>
          <p class="text-slate-300 leading-relaxed">
            Questions about refunds? Contact us at
            <a href="mailto:hi@mintmine.dev" class="text-mint hover:underline">hi@mintmine.dev</a>.
            We're here to help.
          </p>
        </section>
      </article>
    </main>
  </div>
</template>
