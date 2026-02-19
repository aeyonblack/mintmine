<script setup lang="ts">
import { Code2 } from 'lucide-vue-next'
import SettingsSectionHeader from '@/components/settings/SettingsSectionHeader.vue'
</script>

<template>
  <div class="space-y-6">
    <SettingsSectionHeader
      title="Claude Code"
      description="Developer-facing controls for code generation and workflow behavior."
    />

    <section class="rounded-xl border border-secondary bg-surface/50 p-6">
      <div class="max-w-2xl flex items-start gap-3">
        <div class="h-10 w-10 rounded-lg border border-secondary bg-container flex items-center justify-center text-primary shrink-0">
          <Code2 :size="18" />
        </div>
        <div class="space-y-1.5">
          <p class="text-base font-medium text-primary">Coming soon</p>
          <p class="text-sm text-secondary leading-relaxed">
            Code-focused policy controls and templates will live here once the agentic authoring pass is complete.
          </p>
        </div>
      </div>
    </section>
  </div>
</template>
