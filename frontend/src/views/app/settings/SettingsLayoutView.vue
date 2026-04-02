<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '@/layouts/AppLayout.vue'
import { SETTINGS_NAV_ITEMS } from '@/utils/settingsNav'
import { useSettingsStore } from '@/stores/settings'

const route = useRoute()
const settingsStore = useSettingsStore()

const activePath = computed(() => route.path)

function isActive(path: string): boolean {
  return activePath.value === path || activePath.value.startsWith(`${path}/`)
}

onMounted(() => {
  void settingsStore.initialize()
})
</script>

<template>
  <AppLayout content-width="full" :content-inset="false">
    <template #breadcrumbs>
      <div class="flex items-center gap-1.5 text-sm">
        <span class="text-tertiary">Workspace</span>
        <span class="text-subtle">/</span>
        <span class="text-primary font-medium">Settings</span>
      </div>
    </template>

    <template #page-header />

    <div class="mx-auto w-full max-w-[116rem] py-2 lg:py-4">
      <div
        class="grid grid-cols-1 gap-8 lg:grid-cols-[240px_minmax(0,1fr)] lg:gap-12 xl:gap-14 lg:items-start"
      >
        <aside class="w-full shrink-0 lg:w-60">
          <h1 class="text-xl lg:text-2xl font-semibold tracking-tight text-primary mb-5 lg:mb-8">
            Settings
          </h1>

          <nav
            class="inline-flex lg:flex flex-row lg:flex-col gap-1.5 overflow-x-auto lg:overflow-visible scrollbar-hide"
          >
            <RouterLink
              v-for="item in SETTINGS_NAV_ITEMS"
              :key="item.key"
              :to="item.to"
              class="whitespace-nowrap rounded-lg border px-3.5 py-2 text-[15px] font-medium transition-colors"
              :class="
                isActive(item.to)
                  ? 'border-secondary bg-surface-inset text-primary'
                  : 'border-transparent text-secondary hover:border-secondary hover:bg-surface-hover hover:text-primary'
              "
            >
              {{ item.label }}
            </RouterLink>
          </nav>
        </aside>

        <section class="min-w-0 lg:border-l lg:border-strata-900 lg:pl-12">
          <div class="mx-auto w-full max-w-[82rem]">
            <RouterView />
          </div>
        </section>
      </div>
    </div>
  </AppLayout>
</template>
