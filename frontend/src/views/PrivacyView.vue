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
        <h1 class="text-4xl sm:text-5xl font-black text-white mb-4">Privacy Policy</h1>
        <p class="text-slate-400 text-lg mb-12">Last updated: {{ lastUpdated }}</p>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">1. Introduction</h2>
          <p class="text-slate-300 leading-relaxed">
            MintMine ("we", "our", or "us") is committed to protecting your privacy. This Privacy
            Policy explains how we collect, use, disclose, and safeguard your information when you
            use our service.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">2. Information We Collect</h2>
          <p class="text-slate-300 leading-relaxed mb-4">
            We collect information you provide directly to us:
          </p>
          <ul class="list-disc list-inside text-slate-300 space-y-2">
            <li>
              <strong>Account Information:</strong> Email address when you join our waitlist or
              create an account
            </li>
            <li>
              <strong>Usage Data:</strong> Information about how you interact with our service
            </li>
            <li>
              <strong>Payment Information:</strong> Processed securely through our payment provider
              (Lemon Squeezy)
            </li>
          </ul>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">3. How We Use Your Information</h2>
          <p class="text-slate-300 leading-relaxed mb-4">We use the information we collect to:</p>
          <ul class="list-disc list-inside text-slate-300 space-y-2">
            <li>Provide, maintain, and improve our services</li>
            <li>Send you updates, marketing communications, and product announcements</li>
            <li>Process transactions and send related information</li>
            <li>Respond to your comments and questions</li>
            <li>Protect against fraudulent or illegal activity</li>
          </ul>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">4. Data Storage & Security</h2>
          <p class="text-slate-300 leading-relaxed">
            We use industry-standard security measures to protect your data. Your information is
            stored on secure servers provided by Supabase. We do not sell your personal information
            to third parties.
          </p>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">5. Third-Party Services</h2>
          <p class="text-slate-300 leading-relaxed mb-4">
            We use the following third-party services:
          </p>
          <ul class="list-disc list-inside text-slate-300 space-y-2">
            <li><strong>Supabase:</strong> Database and authentication</li>
            <li><strong>Lemon Squeezy:</strong> Payment processing</li>
            <li><strong>Cloudflare:</strong> Hosting and CDN</li>
          </ul>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">6. Your Rights</h2>
          <p class="text-slate-300 leading-relaxed mb-4">You have the right to:</p>
          <ul class="list-disc list-inside text-slate-300 space-y-2">
            <li>Access your personal data</li>
            <li>Correct inaccurate data</li>
            <li>Request deletion of your data</li>
            <li>Opt-out of marketing communications</li>
          </ul>
        </section>

        <section class="mb-10">
          <h2 class="text-2xl font-bold text-white mb-4">7. Contact Us</h2>
          <p class="text-slate-300 leading-relaxed">
            If you have questions about this Privacy Policy, please contact us at
            <a href="mailto:hi@mintmine.dev" class="text-mint hover:underline">hi@mintmine.dev</a>.
          </p>
        </section>
      </article>
    </main>
  </div>
</template>
