<script setup lang="ts">
import { computed } from 'vue'
import { Mail, PlugZap } from 'lucide-vue-next'
import DiscordLogo from '@/assets/discord-svgrepo-com.svg'
import SlackLogo from '@/assets/slack-icon-svgrepo-com.svg'
import TelegramLogo from '@/assets/telegram-svgrepo-com.svg'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

const accountEmail = computed(() => authStore.userEmail || 'your account email')
const summaryCopy = computed(
  () => 'Email delivery is live today. Slack, Discord, and Telegram are staged next.',
)
const detailLine = computed(
  () => `Alerts currently send to ${accountEmail.value}.`,
)

const connectors = computed(() => [
  {
    id: 'email',
    name: 'Email',
    description: `Alerts are delivered to ${accountEmail.value}.`,
    connected: true,
  },
  {
    id: 'slack',
    name: 'Slack',
    description: 'Deliver alerts into your Slack channels.',
    connected: false,
  },
  {
    id: 'discord',
    name: 'Discord',
    description: 'Run searches and receive alerts in Discord.',
    connected: false,
  },
  {
    id: 'telegram',
    name: 'Telegram',
    description: 'Receive alerts and run workflows inside Telegram.',
    connected: false,
  },
])

const connectorLogoMap: Record<string, string> = {
  telegram: TelegramLogo,
  slack: SlackLogo,
  discord: DiscordLogo,
}
</script>

<template>
  <div class="space-y-10 text-primary">
    <section class="space-y-8 border-b border-strata-900 pb-10">
      <div class="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
        <div class="flex gap-5">
          <div class="flex h-14 w-14 shrink-0 items-start justify-center pt-1 text-primary">
            <PlugZap :size="40" :stroke-width="1.6" />
          </div>

          <div class="space-y-3">
            <div class="space-y-1.5">
              <h1 class="text-3xl font-semibold tracking-tight text-primary sm:text-4xl">
                Connectors
              </h1>
              <p class="text-lg leading-8 text-secondary">
                {{ summaryCopy }}
              </p>
            </div>

            <p class="text-sm leading-6 text-tertiary">
              {{ detailLine }}
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="space-y-6">
      <SettingsSectionHeader
        title="Delivery channels"
        description="Email is connected for launch. The remaining destinations stay visible here as upcoming integrations."
      />

      <div class="overflow-hidden rounded-3xl border border-strata-800 bg-surface">
        <div class="border-b border-strata-800 px-5 py-4 lg:px-6">
          <h3 class="text-base font-medium text-primary">Available now</h3>
          <p class="text-sm text-secondary mt-0.5">
            Your signed-in email is active. Other connectors are listed here so the roadmap stays clear.
          </p>
        </div>

        <div class="divide-y divide-strata-800">
          <div
            v-for="connector in connectors"
            :key="connector.id"
            class="px-5 lg:px-6 py-4 flex items-center justify-between gap-3"
          >
            <div class="flex items-center gap-3 min-w-0">
              <div
                class="flex h-10 w-10 items-center justify-center overflow-hidden rounded-xl border border-strata-800 bg-surface-inset"
              >
                <Mail
                  v-if="connector.id === 'email'"
                  :size="18"
                  class="text-primary"
                />
                <img
                  v-else-if="connectorLogoMap[connector.id]"
                  :src="connectorLogoMap[connector.id]"
                  :alt="`${connector.name} logo`"
                  class="h-5 w-5 object-contain"
                />
              </div>

              <div class="min-w-0">
                <p class="text-sm font-medium text-primary">{{ connector.name }}</p>
                <p class="text-xs text-secondary truncate">{{ connector.description }}</p>
              </div>
            </div>

            <div class="flex items-center gap-2 shrink-0">
              <span
                class="text-xs px-2 py-1 rounded-md border"
                :class="
                  connector.connected
                    ? 'border-strata-700 bg-surface-inset text-primary'
                    : 'border-strata-700 bg-surface-inset text-secondary'
                "
              >
                {{ connector.connected ? 'Connected' : 'Coming soon' }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>
