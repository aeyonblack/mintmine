<script setup lang="ts">
import AppLayout from '@/layouts/AppLayout.vue'
import { Search, ChevronRight } from 'lucide-vue-next'

/**
 * Search View
 * Search across keywords, competitors, and mentions
 */
</script>

<template>
  <AppLayout>
    <!-- Breadcrumbs -->
    <template #breadcrumbs>
      <div class="flex items-center gap-1.5 text-sm">
        <span class="text-secondary">Home</span>
        <ChevronRight :size="14" class="text-muted" />
        <span class="text-primary font-medium">Search</span>
      </div>
    </template>

    <!-- Page Header -->
    <template #page-header>
      <div class="mb-6">
        <h1 class="text-3xl font-medium text-primary mb-1">Search</h1>
        <p class="text-secondary">Find keywords, competitors, and mentions across platforms</p>
      </div>
    </template>

    <!-- Main Content -->
    <div class="space-y-6">
      <!-- Search input section -->
      <section class="bg-container rounded-xl shadow-border-xs p-6">
        <div class="relative">
          <Search :size="20" class="absolute left-4 top-1/2 -translate-y-1/2 text-muted" />
          <input
            type="text"
            placeholder="Search keywords, competitors, or mentions..."
            class="w-full bg-surface-inset border border-secondary rounded-lg pl-12 pr-4 py-3 text-primary placeholder:text-muted focus:outline-none focus:ring-2 focus:ring-brand-muted focus:border-brand-muted transition-all"
          />
        </div>
      </section>

      <!-- Results placeholder -->
      <section class="bg-container rounded-xl shadow-border-xs p-6">
        <h2 class="text-lg font-medium text-primary mb-4">Recent Searches</h2>
        <div class="space-y-3">
          <p class="text-secondary text-sm">No recent searches. Start searching to see results here.</p>
        </div>
      </section>
    </div>
  </AppLayout>
</template>
