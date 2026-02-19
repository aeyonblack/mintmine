<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { ExternalLink, MessageCircle } from 'lucide-vue-next'
import DiscordLogo from '@/assets/discord-svgrepo-com.svg'
import GmailLogo from '@/assets/gmail-svgrepo-com.svg'
import SlackLogo from '@/assets/slack-icon-svgrepo-com.svg'
import TelegramLogo from '@/assets/telegram-svgrepo-com.svg'
import WhatsAppLogo from '@/assets/whatsapp-icon-logo-svgrepo-com.svg'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
import { useSettingsStore } from '@/stores/settings'
import { useToast } from '@/composables/useToast'

const settingsStore = useSettingsStore()
const { info: showInfoToast } = useToast()

const connectorLogoMap: Record<string, string> = {
  telegram: TelegramLogo,
  slack: SlackLogo,
  discord: DiscordLogo,
  whatsapp: WhatsAppLogo,
  gmail: GmailLogo,
}

const channelConnectors = computed(() =>
  settingsStore.connectors.filter((item) => item.source === 'channel'),
)
const connectedChannelCount = computed(() => channelConnectors.value.filter((item) => item.connected).length)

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
      description="Connect channels to send alerts where you already work."
    />

    <section class="rounded-xl border border-strata-800/60 bg-surface/50 overflow-hidden">
      <div class="px-5 lg:px-6 py-4 border-b border-strata-800/60 flex items-center justify-between gap-3">
        <div>
          <h3 class="text-base font-medium text-primary">Delivery channels</h3>
          <p class="text-sm text-secondary">
            {{ connectedChannelCount }} connected delivery channels.
          </p>
        </div>
        <button class="px-3.5 py-2 rounded-lg border border-strata-800/60 text-sm text-primary hover:bg-surface-hover transition-colors">
          Browse connectors
        </button>
      </div>

      <div v-if="settingsStore.connectorsLoading" class="px-5 lg:px-6 py-4 space-y-2">
        <div v-for="i in 4" :key="i" class="h-14 rounded-lg border border-strata-800/60 shimmer" />
      </div>

      <div v-else class="divide-y divide-strata-800/60">
        <div class="px-5 lg:px-6 py-3 text-xs uppercase tracking-wide text-tertiary">Channels</div>
        <div
          v-for="connector in channelConnectors"
          :key="connector.id"
          class="px-5 lg:px-6 py-3 flex items-center justify-between gap-3"
        >
          <div class="flex items-center gap-3 min-w-0">
            <div class="h-10 w-10 rounded-lg border border-strata-800/60 bg-container flex items-center justify-center overflow-hidden">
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
                  ? 'border-info/30 text-info bg-info/10'
                  : 'border-strata-800/60 text-tertiary bg-surface-hover'
              "
            >
              {{ connector.connected ? 'Connected' : 'Not connected' }}
            </span>
            <button
              class="px-3 py-1.5 rounded-lg border border-strata-800/60 text-sm text-primary hover:bg-surface-hover transition-colors inline-flex items-center gap-1.5"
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
