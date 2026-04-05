import { createRouter, createWebHistory } from 'vue-router'

import LandingView from '../views/landing/LandingView.vue'
import { trackEngagementEvent } from '@/services/engagement'
import { useAuthStore } from '@/stores/auth'
import { sanitizeInternalPath, shouldTrackPageViewForRoute } from '@/utils/billingAccess'

export type AuthRouteType = 'public' | 'public-only' | 'auth-required' | 'onboarding-only'

declare module 'vue-router' {
  interface RouteMeta {
    auth?: AuthRouteType
  }
}

declare global {
  interface Window {
    gtag?: (...args: unknown[]) => void
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'landing',
      component: LandingView,
      meta: { auth: 'public' },
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/auth/LoginView.vue'),
      meta: { auth: 'public-only' },
    },
    {
      path: '/auth/callback',
      name: 'auth-callback',
      component: () => import('../views/auth/AuthCallbackView.vue'),
      meta: { auth: 'public' },
    },
    {
      path: '/onboarding',
      name: 'onboarding',
      component: () => import('../views/auth/OnboardingView.vue'),
      meta: { auth: 'onboarding-only' },
    },
    {
      path: '/app',
      redirect: '/home/search',
      meta: { auth: 'auth-required' },
    },
    {
      path: '/app/search',
      redirect: '/home/search',
      meta: { auth: 'auth-required' },
    },
    {
      path: '/app/alerts',
      redirect: '/home/alerts',
      meta: { auth: 'auth-required' },
    },
    {
      path: '/app/alerts/:id',
      redirect: (to) => `/home/alerts/${to.params.id}`,
      meta: { auth: 'auth-required' },
    },
    {
      path: '/app/alerts/:alertId/runs/:runId',
      redirect: (to) => `/home/alerts/${to.params.alertId}/runs/${to.params.runId}`,
      meta: { auth: 'auth-required' },
    },
    {
      path: '/app/inbox',
      redirect: '/home/inbox',
      meta: { auth: 'auth-required' },
    },
    {
      path: '/app/library',
      redirect: '/home/library',
      meta: { auth: 'auth-required' },
    },
    {
      path: '/app/engagement',
      redirect: '/home/engagement',
      meta: { auth: 'auth-required' },
    },
    {
      path: '/home',
      redirect: '/home/search',
      meta: { auth: 'auth-required' },
    },
    {
      path: '/home/search',
      name: 'app-search',
      component: () => import('../views/app/SearchView.vue'),
      meta: { auth: 'auth-required' },
    },
    {
      path: '/home/alerts',
      name: 'app-alerts',
      component: () => import('../views/app/AlertsView.vue'),
      meta: { auth: 'auth-required' },
    },
    {
      path: '/home/alerts/:id',
      name: 'app-alert-detail',
      component: () => import('../views/app/AlertDetailView.vue'),
      props: true,
      meta: { auth: 'auth-required' },
    },
    {
      path: '/home/alerts/:alertId/runs/:runId',
      name: 'app-run-detail',
      component: () => import('../views/app/RunDetailView.vue'),
      props: true,
      meta: { auth: 'auth-required' },
    },
    {
      path: '/home/inbox',
      name: 'app-inbox',
      component: () => import('../views/app/InboxView.vue'),
      meta: { auth: 'auth-required' },
    },
    {
      path: '/home/library',
      name: 'app-library',
      component: () => import('../views/app/LibraryView.vue'),
      meta: { auth: 'auth-required' },
    },
    {
      path: '/home/engagement',
      name: 'app-engagement',
      component: () => import('../views/app/EngagementView.vue'),
      meta: { auth: 'auth-required' },
    },
    {
      path: '/settings',
      component: () => import('../views/app/settings/SettingsLayoutView.vue'),
      meta: { auth: 'auth-required' },
      children: [
        {
          path: '',
          redirect: '/settings/general',
        },
        {
          path: 'general',
          name: 'settings-general',
          component: () => import('../views/app/settings/GeneralSettingsView.vue'),
          meta: { auth: 'auth-required' },
        },
        {
          path: 'account',
          name: 'settings-account',
          component: () => import('../views/app/settings/AccountSettingsView.vue'),
          meta: { auth: 'auth-required' },
        },
        {
          path: 'billing',
          name: 'settings-billing',
          component: () => import('../views/app/settings/BillingSettingsView.vue'),
          meta: { auth: 'auth-required' },
        },
        {
          path: 'billing/review',
          name: 'settings-billing-review',
          component: () => import('../views/app/settings/BillingReviewSettingsView.vue'),
          meta: { auth: 'auth-required' },
        },
        {
          path: 'usage',
          name: 'settings-usage',
          component: () => import('../views/app/settings/UsageSettingsView.vue'),
          meta: { auth: 'auth-required' },
        },
        {
          path: 'billing/overview',
          redirect: '/settings/billing',
        },
        {
          path: 'billing/usage',
          redirect: '/settings/usage',
        },
        {
          path: 'billing/history',
          redirect: '/settings/billing',
        },
        {
          path: 'capabilities',
          redirect: '/settings/general',
        },
        {
          path: 'connectors',
          name: 'settings-connectors',
          component: () => import('../views/app/settings/ConnectorsSettingsView.vue'),
          meta: { auth: 'auth-required' },
        },
        {
          path: 'claude-code',
          redirect: '/settings/general',
        },
      ],
    },
    {
      path: '/upgrade',
      name: 'upgrade',
      component: () => import('../views/app/UpgradeView.vue'),
      meta: { auth: 'auth-required' },
    },
    {
      path: '/upgrade/review',
      name: 'upgrade-review',
      component: () => import('../views/app/UpgradeReviewView.vue'),
      meta: { auth: 'auth-required' },
    },
    {
      path: '/blog',
      name: 'blog',
      component: () => import('../views/blog/BlogIndexView.vue'),
      meta: { auth: 'public' },
    },
    {
      path: '/blog/:slug',
      name: 'blog-post',
      component: () => import('../views/blog/BlogPostView.vue'),
      props: true,
      meta: { auth: 'public' },
    },
    {
      path: '/privacy',
      name: 'privacy',
      component: () => import('../views/landing/PrivacyView.vue'),
      meta: { auth: 'public' },
    },
    {
      path: '/terms',
      name: 'terms',
      component: () => import('../views/landing/TermsView.vue'),
      meta: { auth: 'public' },
    },
    {
      path: '/refund',
      name: 'refund',
      component: () => import('../views/landing/RefundView.vue'),
      meta: { auth: 'public' },
    },
  ],
  scrollBehavior(_to, _from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    }
    return { top: 0 }
  },
})

router.beforeEach(async (to) => {
  const authStore = useAuthStore()
  if (!authStore.isReady) {
    await authStore.initialize()
  }

  const authMode: AuthRouteType = (to.meta.auth as AuthRouteType) || 'public'

  if (authMode === 'public-only') {
    if (!authStore.isAuthenticated) {
      return true
    }

    try {
      await authStore.ensureAppUser()
    } catch {
      await authStore.signOut()
      return true
    }

    if (authStore.isDisabled) {
      await authStore.signOut()
      return { path: '/login', query: { error: 'access_denied' } }
    }

    if (authStore.needsOnboarding) {
      return { path: '/onboarding' }
    }

    const nextPath = sanitizeInternalPath(to.query.next)
    return nextPath || '/home/search'
  }

  if (authMode === 'auth-required' || authMode === 'onboarding-only') {
    if (!authStore.isAuthenticated) {
      return {
        path: '/login',
        query: { next: to.fullPath },
      }
    }

    try {
      await authStore.ensureAppUser()
    } catch {
      await authStore.signOut()
      return {
        path: '/login',
        query: { next: to.fullPath },
      }
    }

    if (authStore.isDisabled) {
      await authStore.signOut()
      return { path: '/login', query: { error: 'access_denied' } }
    }

    if (authMode === 'onboarding-only') {
      if (!authStore.needsOnboarding) {
        return '/home/search'
      }
      return true
    }

    if (authStore.needsOnboarding) {
      return {
        path: '/onboarding',
        query: { next: to.fullPath },
      }
    }

  }

  return true
})

// Track page views for SPA navigation
router.afterEach((to) => {
  const authStore = useAuthStore()

  if (window.gtag) {
    window.gtag('config', 'G-C6KY04DMEF', {
      page_path: to.fullPath,
    })
  }

  if (shouldTrackPageViewForRoute(to.path, authStore.billingGateRequired)) {
    trackEngagementEvent({
      event_name: 'ui.page_view',
      source: 'web',
      platform: 'web',
      entity_type: 'page',
      entity_id: to.path,
      metadata: {
        route_name: String(to.name || ''),
        full_path: to.fullPath,
      },
    })
  }
})

export default router
