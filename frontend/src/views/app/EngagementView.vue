<script setup lang="ts">
import AppLayout from '@/layouts/AppLayout.vue'
import { TrendingUp, Users, MessageSquare } from 'lucide-vue-next'

/**
 * Engagement View
 * Track engagement metrics and community growth
 */
</script>

<template>
  <AppLayout>
    <!-- Breadcrumbs -->
    <template #breadcrumbs>
      <div class="flex items-center gap-1.5 text-sm">
        <span class="text-primary font-medium">Engagement</span>
      </div>
    </template>

    <!-- Page Header -->
    <template #page-header>
      <div class="mb-6">
        <h1 class="text-3xl font-medium text-primary mb-1">Engagement</h1>
        <p class="text-secondary">Track your engagement metrics and community growth</p>
      </div>
    </template>

    <!-- Main Content -->
    <div class="space-y-6">
      <!-- Metrics Grid -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div class="bg-container rounded-xl shadow-border-xs p-6">
          <div class="flex items-center gap-3 mb-3">
            <div class="w-10 h-10 rounded-lg bg-success-muted flex items-center justify-center">
              <TrendingUp :size="20" class="text-success" />
            </div>
            <div>
              <p class="text-2xl font-semibold text-primary">2.4k</p>
              <p class="text-sm text-muted">Total Mentions</p>
            </div>
          </div>
          <div class="flex items-center gap-2 text-xs">
            <span class="text-success">+12%</span>
            <span class="text-muted">vs last week</span>
          </div>
        </div>

        <div class="bg-container rounded-xl shadow-border-xs p-6">
          <div class="flex items-center gap-3 mb-3">
            <div class="w-10 h-10 rounded-lg bg-brand-muted flex items-center justify-center">
              <Users :size="20" class="text-brand" />
            </div>
            <div>
              <p class="text-2xl font-semibold text-primary">856</p>
              <p class="text-sm text-muted">Active Users</p>
            </div>
          </div>
          <div class="flex items-center gap-2 text-xs">
            <span class="text-success">+8%</span>
            <span class="text-muted">vs last week</span>
          </div>
        </div>

        <div class="bg-container rounded-xl shadow-border-xs p-6">
          <div class="flex items-center gap-3 mb-3">
            <div class="w-10 h-10 rounded-lg bg-info-muted flex items-center justify-center">
              <MessageSquare :size="20" class="text-info" />
            </div>
            <div>
              <p class="text-2xl font-semibold text-primary">1.2k</p>
              <p class="text-sm text-muted">Conversations</p>
            </div>
          </div>
          <div class="flex items-center gap-2 text-xs">
            <span class="text-error">-3%</span>
            <span class="text-muted">vs last week</span>
          </div>
        </div>
      </div>

      <!-- Engagement Chart Placeholder -->
      <section class="bg-container rounded-xl shadow-border-xs p-6">
        <h2 class="text-lg font-medium text-primary mb-4">Engagement Over Time</h2>
        <div class="h-64 flex items-center justify-center border border-secondary rounded-lg">
          <p class="text-secondary text-sm">Chart will be displayed here</p>
        </div>
      </section>

      <!-- Top Performing Content -->
      <section class="bg-container rounded-xl shadow-border-xs p-6">
        <h2 class="text-lg font-medium text-primary mb-4">Top Performing Content</h2>
        <p class="text-secondary text-sm">Your most engaging content and mentions</p>
      </section>
    </div>
  </AppLayout>
</template>
