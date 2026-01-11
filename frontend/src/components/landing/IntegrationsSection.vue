<script setup lang="ts">
import { Workflow } from 'lucide-vue-next'
import LogoSvg from '@/assets/logo_mintmine.svg'
import SlackLogo from '@/assets/slack-icon-svgrepo-com.svg'
import DiscordLogo from '@/assets/discord-svgrepo-com.svg'
import GmailLogo from '@/assets/gmail-svgrepo-com.svg'
import WhatsAppLogo from '@/assets/whatsapp-icon-logo-svgrepo-com.svg'
</script>

<template>
  <section id="integrations" class="relative px-4 sm:px-6 lg:px-8 py-20 sm:py-28 overflow-hidden">
    <!-- Background gradient -->
    <div class="absolute inset-0 bg-gradient-to-b from-strata-950 via-strata-900/30 to-strata-950"></div>

    <div class="relative max-w-5xl mx-auto">
      <!-- Section Header -->
      <div class="text-center mb-12 sm:mb-16">
        <div
          class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-strata-800/80 border border-strata-700 text-xs font-medium text-mint mb-6"
        >
          <Workflow :size="12" />
          <span>Integrations</span>
        </div>

        <h2 class="text-3xl sm:text-4xl md:text-5xl font-black text-white mb-5 tracking-tight">
          Fits Right Into
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-mint to-mint-glow">
            Your Workflow
          </span>
        </h2>
        <p class="text-slate-400 text-lg sm:text-xl max-w-2xl mx-auto leading-relaxed">
          Get insights delivered where you already work. No context switching.
        </p>
      </div>

      <!-- Keyboard Layout -->
      <div class="relative flex justify-center">
        <!-- Keyboard Grid - Perspective Container -->
        <div class="relative" style="perspective: 1000px;">
          <!-- Keyboard Surface -->
          <div
            class="grid gap-3 sm:gap-4"
            style="transform: rotateX(10deg); transform-style: preserve-3d;"
          >
            <!-- Row 1 -->
            <div class="flex justify-center gap-3 sm:gap-4">
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800/40 border border-strata-700/30"></div>
              <!-- Gmail -->
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800 border border-strata-600/50 flex items-center justify-center shadow-lg shadow-black/30 hover:scale-105 hover:border-mint/30 transition-all duration-300 cursor-pointer group">
                <img :src="GmailLogo" alt="Gmail" class="w-8 h-8 sm:w-12 sm:h-12 object-contain group-hover:scale-110 transition-transform" />
              </div>
              <!-- Slack -->
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800 border border-strata-600/50 flex items-center justify-center shadow-lg shadow-black/30 hover:scale-105 hover:border-mint/30 transition-all duration-300 cursor-pointer group">
                <img :src="SlackLogo" alt="Slack" class="w-8 h-8 sm:w-12 sm:h-12 object-contain group-hover:scale-110 transition-transform" />
              </div>
              <!-- WhatsApp -->
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800 border border-strata-600/50 flex items-center justify-center shadow-lg shadow-black/30 hover:scale-105 hover:border-mint/30 transition-all duration-300 cursor-pointer group">
                <img :src="WhatsAppLogo" alt="WhatsApp" class="w-8 h-8 sm:w-12 sm:h-12 object-contain group-hover:scale-110 transition-transform" />
              </div>
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800/40 border border-strata-700/30"></div>
            </div>

            <!-- Row 2 -->
            <div class="flex justify-center gap-3 sm:gap-4">
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800/40 border border-strata-700/30"></div>
              <!-- Discord -->
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800 border border-strata-600/50 flex items-center justify-center shadow-lg shadow-black/30 hover:scale-105 hover:border-mint/30 transition-all duration-300 cursor-pointer group">
                <img :src="DiscordLogo" alt="Discord" class="w-8 h-8 sm:w-12 sm:h-12 object-contain group-hover:scale-110 transition-transform" />
              </div>
              <!-- MintMine Center - Larger -->
              <div class="w-20 h-20 sm:w-28 sm:h-28 rounded-2xl bg-gradient-to-br from-mint/20 to-strata-800 border-2 border-mint/40 flex items-center justify-center shadow-2xl shadow-mint/20 relative">
                <div class="absolute inset-0 rounded-2xl bg-mint/5 animate-pulse"></div>
                <img :src="LogoSvg" alt="MintMine" class="w-12 h-12 sm:w-16 sm:h-16 object-contain relative z-10" />
              </div>
              <!-- GitHub -->
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800 border border-strata-600/50 flex items-center justify-center shadow-lg shadow-black/30 hover:scale-105 hover:border-mint/30 transition-all duration-300 cursor-pointer group">
                <svg viewBox="0 0 24 24" class="w-8 h-8 sm:w-12 sm:h-12 text-white group-hover:scale-110 transition-transform" fill="currentColor">
                  <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                </svg>
              </div>
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800/40 border border-strata-700/30"></div>
            </div>

            <!-- Row 3 -->
            <div class="flex justify-center gap-3 sm:gap-4">
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800/40 border border-strata-700/30"></div>
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800/40 border border-strata-700/30"></div>
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800/40 border border-strata-700/30"></div>
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800/40 border border-strata-700/30"></div>
              <div class="w-14 h-14 sm:w-20 sm:h-20 rounded-xl bg-strata-800/40 border border-strata-700/30"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- Integration Labels -->
      <div class="flex flex-wrap justify-center gap-6 sm:gap-10 mt-12">
        <div class="flex items-center gap-3">
          <img :src="SlackLogo" alt="Slack" class="w-6 h-6" />
          <div>
            <p class="text-white font-bold text-sm">Slack</p>
            <p class="text-slate-500 text-xs">Get alerts in channels</p>
          </div>
        </div>
        <div class="flex items-center gap-3">
          <img :src="DiscordLogo" alt="Discord" class="w-6 h-6" />
          <div>
            <p class="text-white font-bold text-sm">Discord</p>
            <p class="text-slate-500 text-xs">Bot notifications</p>
          </div>
        </div>
        <div class="flex items-center gap-3">
          <img :src="GmailLogo" alt="Gmail" class="w-6 h-6" />
          <div>
            <p class="text-white font-bold text-sm">Gmail</p>
            <p class="text-slate-500 text-xs">Email insights</p>
          </div>
        </div>
        <div class="flex items-center gap-3">
          <img :src="WhatsAppLogo" alt="WhatsApp" class="w-6 h-6" />
          <div>
            <p class="text-white font-bold text-sm">WhatsApp</p>
            <p class="text-slate-500 text-xs">Instant alerts</p>
          </div>
        </div>
        <div class="flex items-center gap-3">
          <svg viewBox="0 0 24 24" class="w-6 h-6 text-white" fill="currentColor">
            <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
          </svg>
          <div>
            <p class="text-white font-bold text-sm">GitHub</p>
            <p class="text-slate-500 text-xs">Create issues directly</p>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
