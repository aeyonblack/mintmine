<script setup lang="ts">
import { Mail } from 'lucide-vue-next'
import WhatsAppIcon from '@/assets/whatsapp-icon-logo-svgrepo-com.svg'
import TelegramIcon from '@/assets/telegram-svgrepo-com.svg'
import SlackIcon from '@/assets/slack-icon-svgrepo-com.svg'
import DiscordIcon from '@/assets/discord-svgrepo-com.svg'

/**
 * Delivery Channel Icons Component
 * Displays delivery channel icons (Email, WhatsApp, Telegram, Slack, Discord)
 */

const props = defineProps<{
  channels: string[]
  size?: 'sm' | 'md'
}>()

const iconSize = props.size === 'sm' ? 14 : 16
</script>

<template>
  <div class="flex items-center gap-2">
    <div
      v-for="channel in channels"
      :key="channel"
      class="shrink-0 flex items-center justify-center"
      :title="channel.charAt(0).toUpperCase() + channel.slice(1)"
    >
      <Mail v-if="channel === 'email'" :size="iconSize" class="text-tertiary" />
      <img
        v-else-if="channel === 'whatsapp'"
        :src="WhatsAppIcon"
        :alt="'WhatsApp'"
        :class="size === 'sm' ? 'w-4.5 h-4.5' : 'w-5 h-5'"
      />
      <img
        v-else-if="channel === 'telegram'"
        :src="TelegramIcon"
        :alt="'Telegram'"
        :class="size === 'sm' ? 'w-4.5 h-4.5' : 'w-5 h-5'"
      />
      <img
        v-else-if="channel === 'slack'"
        :src="SlackIcon"
        :alt="'Slack'"
        :class="size === 'sm' ? 'w-4.5 h-4.5' : 'w-5 h-5'"
      />
      <img
        v-else-if="channel === 'discord'"
        :src="DiscordIcon"
        :alt="'Discord'"
        :class="size === 'sm' ? 'w-4.5 h-4.5' : 'w-5 h-5'"
      />
    </div>
  </div>
</template>
