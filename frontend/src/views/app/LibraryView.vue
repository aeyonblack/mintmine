<script setup lang="ts">
import AppLayout from '@/layouts/AppLayout.vue'
import { BookOpen, FileText, Star } from 'lucide-vue-next'

/**
 * Library View
 * Saved searches, reports, and insights
 */
</script>

<template>
  <AppLayout>
    <!-- Breadcrumbs -->
    <template #breadcrumbs>
      <div class="flex items-center gap-1.5 text-sm">
        <span class="text-primary font-medium">Library</span>
      </div>
    </template>

    <!-- Page Header -->
    <template #page-header>
      <div class="mb-6">
        <h1 class="text-3xl font-medium text-primary mb-1">Library</h1>
        <p class="text-secondary">Your saved searches, reports, and insights</p>
      </div>
    </template>

    <!-- Main Content -->
    <div class="space-y-6">
      <!-- Saved Items Grid -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div
          class="bg-container rounded-xl shadow-border-xs p-6 hover:shadow-border-md transition-all"
        >
          <div class="flex items-center gap-3 mb-3">
            <div class="w-10 h-10 rounded-lg bg-brand-muted flex items-center justify-center">
              <BookOpen :size="20" class="text-brand" />
            </div>
            <h3 class="text-lg font-medium text-primary">Saved Searches</h3>
          </div>
          <p class="text-secondary text-sm">Quick access to your frequently used searches</p>
        </div>

        <div
          class="bg-container rounded-xl shadow-border-xs p-6 hover:shadow-border-md transition-all"
        >
          <div class="flex items-center gap-3 mb-3">
            <div class="w-10 h-10 rounded-lg bg-info-muted flex items-center justify-center">
              <FileText :size="20" class="text-info" />
            </div>
            <h3 class="text-lg font-medium text-primary">Reports</h3>
          </div>
          <p class="text-secondary text-sm">Generated reports and analytics</p>
        </div>

        <div
          class="bg-container rounded-xl shadow-border-xs p-6 hover:shadow-border-md transition-all"
        >
          <div class="flex items-center gap-3 mb-3">
            <div class="w-10 h-10 rounded-lg bg-warning-muted flex items-center justify-center">
              <Star :size="20" class="text-warning" />
            </div>
            <h3 class="text-lg font-medium text-primary">Insights</h3>
          </div>
          <p class="text-secondary text-sm">Key insights and findings</p>
        </div>
      </div>

      <!-- Recent Items -->
      <section class="bg-container rounded-xl shadow-border-xs p-6">
        <h2 class="text-lg font-medium text-primary mb-4">Recent Items</h2>
        <p class="text-secondary text-sm">Your recently saved items will appear here</p>
      </section>
    </div>
  </AppLayout>
</template>
