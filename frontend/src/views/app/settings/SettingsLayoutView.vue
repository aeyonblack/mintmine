<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '@/layouts/AppLayout.vue'
import ToastContainer from '@/components/ui/ToastContainer.vue'
import { SETTINGS_NAV_ITEMS } from '@/utils/settingsNav'
import { useSettingsStore } from '@/stores/settings'

const route = useRoute()
const settingsStore = useSettingsStore()

const activePath = computed(() => route.path)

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

    <div class="mx-auto w-full max-w-[1760px] py-4 lg:py-8">
      <div class="grid grid-cols-1 lg:grid-cols-[240px_minmax(0,1fr)] gap-8 lg:gap-12 xl:gap-14 lg:items-start">
        <aside class="w-full lg:w-[240px] shrink-0">
          <h1 class="text-4xl lg:text-5xl font-semibold tracking-tight text-primary mb-5 lg:mb-8">
            Settings
          </h1>

          <nav class="inline-flex lg:flex flex-row lg:flex-col gap-1.5 overflow-x-auto lg:overflow-visible scrollbar-hide">
            <RouterLink
              v-for="item in SETTINGS_NAV_ITEMS"
              :key="item.key"
              :to="item.to"
              class="px-3.5 py-2.5 rounded-lg text-[15px] font-medium transition-colors whitespace-nowrap border border-transparent"
              :class="
                activePath === item.to
                  ? 'bg-container text-primary border-strata-800/60'
                  : 'text-secondary hover:text-primary hover:bg-surface-hover hover:border-strata-800/60'
              "
            >
              {{ item.label }}
            </RouterLink>
          </nav>
        </aside>

        <section class="min-w-0 lg:border-l lg:border-strata-800/60 lg:pl-10">
          <div class="mx-auto w-full max-w-[1180px]">
            <RouterView />
          </div>
        </section>
      </div>
    </div>

    <ToastContainer />
  </AppLayout>
</template>
