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
        <h1 class="text-4xl sm:text-5xl font-black text-white mb-4">Terms of Service</h1>
        <p class="text-slate-400 text-lg mb-12">Last updated: {{ lastUpdated }}</p>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">1. Acceptance of Terms</h2>
          <p class="text-slate-300 leading-relaxed">
            By accessing or using MintMine ("Service"), you agree to be bound by these Terms of
            Service. If you do not agree to these terms, do not use the Service.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">2. Description of Service</h2>
          <p class="text-slate-300 leading-relaxed">
            MintMine is a market research tool that aggregates and analyzes publicly available user
            feedback from various platforms including Reddit, GitHub, YouTube, and app stores. We
            provide AI-powered insights to help you identify product opportunities.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">3. User Accounts</h2>
          <p class="text-slate-300 leading-relaxed mb-4">
            To use certain features of the Service, you must:
          </p>
          <ul class="list-disc list-inside text-slate-300 space-y-2">
            <li>Create an account with accurate information</li>
            <li>Maintain the security of your account credentials</li>
            <li>Notify us immediately of any unauthorized access</li>
            <li>Be at least 18 years old or have parental consent</li>
          </ul>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">4. Acceptable Use</h2>
          <p class="text-slate-300 leading-relaxed mb-4">You agree not to:</p>
          <ul class="list-disc list-inside text-slate-300 space-y-2">
            <li>Use the Service for any illegal purpose</li>
            <li>Attempt to reverse engineer or copy the Service</li>
            <li>Interfere with or disrupt the Service</li>
            <li>Resell or redistribute the Service without permission</li>
            <li>Use automated systems to access the Service beyond normal usage</li>
          </ul>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">5. Intellectual Property</h2>
          <p class="text-slate-300 leading-relaxed">
            The Service and its original content, features, and functionality are owned by MintMine
            and are protected by international copyright, trademark, and other intellectual property
            laws.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">6. Payment & Subscriptions</h2>
          <p class="text-slate-300 leading-relaxed mb-4">For paid features:</p>
          <ul class="list-disc list-inside text-slate-300 space-y-2">
            <li>Payments are processed securely through Lemon Squeezy</li>
            <li>Subscriptions renew automatically unless cancelled</li>
            <li>You may cancel your subscription at any time</li>
            <li>Refunds are subject to our Refund Policy</li>
          </ul>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">7. Limitation of Liability</h2>
          <p class="text-slate-300 leading-relaxed">
            MintMine shall not be liable for any indirect, incidental, special, consequential, or
            punitive damages resulting from your use of the Service. Our total liability shall not
            exceed the amount you paid us in the past 12 months.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">8. Changes to Terms</h2>
          <p class="text-slate-300 leading-relaxed">
            We reserve the right to modify these terms at any time. We will notify users of
            significant changes via email or through the Service. Continued use after changes
            constitutes acceptance.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">9. Contact</h2>
          <p class="text-slate-300 leading-relaxed">
            For questions about these Terms, contact us at
            <a href="mailto:hi@mintmine.dev" class="text-mint hover:underline">hi@mintmine.dev</a>.
          </p>
        </section>
      </article>
    </main>
  </div>
</template>
