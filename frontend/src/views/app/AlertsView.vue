<script setup lang="ts">
import AppLayout from '@/layouts/AppLayout.vue'

/**
 * Smart Alerts View
 * Monitor important mentions, keywords, and competitor activity
 */
</script>

<template>
  <AppLayout>
    <!-- Breadcrumbs -->
    <template #breadcrumbs>
      <div class="flex items-center gap-1.5 text-sm">
        <span class="text-primary font-medium">Smart Alerts</span>
      </div>
    </template>

    <!-- Page Header -->
    <template #page-header>
      <div class="mb-6">
        <h1 class="text-3xl font-medium text-primary mb-1">Smart Alerts</h1>
        <p class="text-secondary">Get notified about important mentions and activity</p>
      </div>
    </template>

    <!-- Main Content -->
    <div class="space-y-6">
      <!-- Active Alerts -->
      <section class="bg-container rounded-xl shadow-border-xs overflow-hidden">
        <div class="p-6 border-b border-secondary">
          <div class="flex items-center justify-between">
            <h2 class="text-lg font-medium text-primary">Active Alerts</h2>
            <span class="text-sm text-muted">3 active</span>
          </div>
        </div>

        <div class="p-6">
          <p class="text-secondary text-sm">
            No new alerts. We'll notify you when something important happens.
          </p>
        </div>
      </section>

      <!-- Alert Settings -->
      <section class="bg-container rounded-xl shadow-border-xs p-6">
        <h2 class="text-lg font-medium text-primary mb-4">Alert Settings</h2>
        <p class="text-secondary text-sm">
          Configure your notification preferences and alert thresholds
        </p>
      </section>
    </div>
  </AppLayout>
</template>
