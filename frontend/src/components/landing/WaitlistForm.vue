<script setup lang="ts">
import { ref } from 'vue'
import { createClient } from '@supabase/supabase-js'
import { CheckCircle2, ArrowRight, Loader2 } from 'lucide-vue-next'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL
const supabasePublishableKey = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY
const supabase = createClient(supabaseUrl, supabasePublishableKey)

const email = ref('')
const botField = ref('') // Honeypot to catch bots
const loading = ref(false)
const status = ref<'idle' | 'success' | 'error'>('idle')
const errorMessage = ref('')

const joinWaitlist = async () => {
  // Bot detection: If the honeypot field is filled, it's a bot
  // Pretend it worked so the bot goes away
  if (botField.value) {
    status.value = 'success'
    return
  }

  if (!email.value || !email.value.includes('@')) {
    errorMessage.value = 'Please enter a valid email address'
    status.value = 'error'
    return
  }

  loading.value = true
  errorMessage.value = ''

  try {
    const { error } = await supabase.from('waitlist').insert({ email: email.value })

    if (error) {
      console.error(error)
      if (error.code === '23505') {
        errorMessage.value = "You're already on the list!"
        status.value = 'success'
        localStorage.setItem('mintmine_waitlist_joined', 'true')
      } else {
        errorMessage.value = 'Something went wrong. Please try again.'
        status.value = 'error'
      }
    } else {
      status.value = 'success'
      email.value = ''
      localStorage.setItem('mintmine_waitlist_joined', 'true')
    }
  } catch {
    errorMessage.value = 'Network error. Please try again.'
    status.value = 'error'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="w-full max-w-md">
    <!-- Success State -->
    <div
      v-if="status === 'success' && !errorMessage.includes('already')"
      class="bg-mint/10 border border-mint/30 text-mint-glow p-5 rounded-2xl flex items-center justify-center gap-3"
    >
      <CheckCircle2 :size="22" class="flex-shrink-0" />
      <span class="font-semibold">You're on the list! We'll be in touch soon.</span>
    </div>

    <!-- Already Subscribed -->
    <div
      v-else-if="status === 'success' && errorMessage.includes('already')"
      class="bg-gold/10 border border-gold/30 text-gold p-5 rounded-2xl flex items-center justify-center gap-3"
    >
      <CheckCircle2 :size="22" class="flex-shrink-0" />
      <span class="font-semibold">{{ errorMessage }}</span>
    </div>

    <!-- Form -->
    <form v-else @submit.prevent="joinWaitlist" class="space-y-3">
      <!-- Honeypot field - hidden from humans, visible to bots -->
      <input
        v-model="botField"
        type="text"
        name="favorite_color"
        tabindex="-1"
        autocomplete="off"
        style="opacity: 0; position: absolute; top: 0; left: 0; height: 0; width: 0; z-index: -1"
        aria-hidden="true"
      />

      <div class="flex flex-col sm:flex-row gap-3">
        <input
          v-model="email"
          type="email"
          placeholder="you@startup.com"
          required
          :disabled="loading"
          class="flex-1 bg-strata-900/60 border border-strata-700 text-white placeholder:text-slate-500 px-5 py-4 rounded-xl focus:outline-none focus:ring-2 focus:ring-mint/50 focus:border-mint/50 transition-all backdrop-blur-sm disabled:opacity-50"
        />
        <button
          type="submit"
          :disabled="loading"
          class="bg-mint hover:bg-mint-glow text-strata-950 font-bold px-6 py-4 rounded-xl transition-all shadow-lg shadow-mint/20 hover:shadow-mint/40 hover:scale-[1.02] active:scale-[0.98] disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100 flex items-center justify-center gap-2 whitespace-nowrap"
        >
          <Loader2 v-if="loading" :size="18" class="animate-spin" />
          <template v-else>
            Get Early Access
            <ArrowRight :size="18" />
          </template>
        </button>
      </div>

      <!-- Error Message -->
      <p v-if="status === 'error'" class="text-pain text-sm text-center">
        {{ errorMessage }}
      </p>

      <!-- Subtext -->
      <p class="text-slate-500 text-sm text-center pt-1">
        Get early access & receive <span class="text-mint font-semibold">50% off</span> all pricing plans.
      </p>
    </form>
  </div>
</template>
