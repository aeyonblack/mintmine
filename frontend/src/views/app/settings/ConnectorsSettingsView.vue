<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { ExternalLink, MessageCircle } from 'lucide-vue-next'
import DiscordLogo from '@/assets/discord-svgrepo-com.svg'
import GmailLogo from '@/assets/gmail-svgrepo-com.svg'
import SlackLogo from '@/assets/slack-icon-svgrepo-com.svg'
import TelegramLogo from '@/assets/telegram-svgrepo-com.svg'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const { info: showInfoToast } = useToast()

const connectorLogoMap: Record<string, string> = {
  telegram: TelegramLogo,
  slack: SlackLogo,
  discord: DiscordLogo,
  gmail: GmailLogo,
}

const channelConnectors = computed(() =>
  settingsStore.connectors.filter((item) => item.source === 'channel' && item.id !== 'whatsapp'),
)

function openConnector(connector: { actionUrl: string | null }) {
  if (!connector.actionUrl || connector.actionUrl === '#') {
    showInfoToast('Coming soon', 'This connector flow is not wired yet for MVP')
    return
  }

  if (connector.actionUrl.startsWith('/')) {
    window.location.href = connector.actionUrl
    return
  }

  window.open(connector.actionUrl, '_blank', 'noopener,noreferrer')
}

onMounted(() => {
  if (settingsStore.connectors.length === 0) {
    void settingsStore.refreshConnectors()
  }
})
</script>

<template>
  <div class="space-y-6">
    <SettingsSectionHeader
      title="Connectors"
      description="Connect delivery channels to send alerts where your team works."
    />

    <section class="rounded-xl border border-secondary bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-secondary">
        <h3 class="text-base font-medium text-primary">Delivery channels</h3>
        <p class="text-sm text-secondary mt-0.5">
          Configure Telegram, Slack, and Discord delivery.
        </p>
      </div>

      <div v-if="settingsStore.connectorsLoading" class="px-5 lg:px-6 py-4 space-y-2">
        <div v-for="i in 3" :key="i" class="h-14 rounded-lg border border-secondary shimmer" />
      </div>

      <div v-else-if="channelConnectors.length === 0" class="px-5 lg:px-6 py-6">
        <p class="text-sm text-secondary">No connectors available yet.</p>
      </div>

      <div v-else class="divide-y divide-strata-800/50">
        <div
          v-for="connector in channelConnectors"
          :key="connector.id"
          class="px-5 lg:px-6 py-4 flex items-center justify-between gap-3"
        >
          <div class="flex items-center gap-3 min-w-0">
            <div
              class="h-10 w-10 rounded-lg border border-secondary bg-container flex items-center justify-center overflow-hidden"
            >
              <img
                v-if="connectorLogoMap[connector.id]"
                :src="connectorLogoMap[connector.id]"
                :alt="`${connector.name} logo`"
                class="h-5 w-5 object-contain"
              />
              <component v-else :is="MessageCircle" :size="18" class="text-primary" />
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
                  ? 'border-secondary text-info bg-info/10'
                  : 'border-secondary text-secondary bg-container'
              "
            >
              {{ connector.connected ? 'Connected' : 'Not connected' }}
            </span>
            <button
              class="px-3 py-1.5 rounded-lg border border-secondary text-sm text-primary hover:bg-surface-hover transition-colors inline-flex items-center gap-1.5"
              @click="openConnector(connector)"
            >
              <span>{{ connector.actionLabel }}</span>
              <ExternalLink :size="14" />
            </button>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>
