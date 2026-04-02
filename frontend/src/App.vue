<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter, RouterView } from 'vue-router'
import ToastContainer from '@/components/ui/ToastContainer.vue'
import type { BillingInterruptDetail } from '@/utils/billingAccess'
import {
  BILLING_INTERRUPT_EVENT,
  buildUpgradePathFromInterrupt,
  shouldHandleBillingInterrupt,
} from '@/utils/billingAccess'

const router = useRouter()
const route = useRoute()

let lastBillingRedirectAt = 0

function handleBillingInterrupt(event: Event) {
  const detail = (event as CustomEvent<BillingInterruptDetail>).detail
  if (!detail) return
  if (!shouldHandleBillingInterrupt(route.path)) return

  const now = Date.now()
  if (now - lastBillingRedirectAt < 500) return
  lastBillingRedirectAt = now

  const upgradePath = buildUpgradePathFromInterrupt(detail, route.fullPath)
  if (upgradePath === route.fullPath) return
  void router.push(upgradePath)
}

onMounted(() => {
  if (typeof window !== 'undefined') {
    window.addEventListener(BILLING_INTERRUPT_EVENT, handleBillingInterrupt as EventListener)
  }
})

onUnmounted(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener(BILLING_INTERRUPT_EVENT, handleBillingInterrupt as EventListener)
  }
})
</script>

<template>
  <RouterView />
  <ToastContainer />
</template>
