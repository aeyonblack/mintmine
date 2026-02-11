import { createRouter, createWebHistory } from 'vue-router'
import LandingView from '../views/landing/LandingView.vue'
import { trackEngagementEvent } from '@/services/engagement'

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
    },
    {
      path: '/app',
      redirect: '/app/search',
    },
    {
      path: '/app/search',
      name: 'app-search',
      component: () => import('../views/app/SearchView.vue'),
    },
    {
      path: '/app/alerts',
      name: 'app-alerts',
      component: () => import('../views/app/AlertsView.vue'),
    },
    {
      path: '/app/alerts/:id',
      name: 'app-alert-detail',
      component: () => import('../views/app/AlertDetailView.vue'),
      props: true,
    },
    {
      path: '/app/alerts/:alertId/runs/:runId',
      name: 'app-run-detail',
      component: () => import('../views/app/RunDetailView.vue'),
      props: true,
    },
    {
      path: '/app/inbox',
      name: 'app-inbox',
      component: () => import('../views/app/InboxView.vue'),
    },
    {
      path: '/app/library',
      name: 'app-library',
      component: () => import('../views/app/LibraryView.vue'),
    },
    {
      path: '/app/engagement',
      name: 'app-engagement',
      component: () => import('../views/app/EngagementView.vue'),
    },
    {
      path: '/blog',
      name: 'blog',
      component: () => import('../views/blog/BlogIndexView.vue'),
    },
    {
      path: '/blog/:slug',
      name: 'blog-post',
      component: () => import('../views/blog/BlogPostView.vue'),
      props: true,
    },
    {
      path: '/privacy',
      name: 'privacy',
      component: () => import('../views/landing/PrivacyView.vue'),
    },
    {
      path: '/terms',
      name: 'terms',
      component: () => import('../views/landing/TermsView.vue'),
    },
    {
      path: '/refund',
      name: 'refund',
      component: () => import('../views/landing/RefundView.vue'),
    },
  ],
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    }
    return { top: 0 }
  },
})

// Track page views for SPA navigation
router.afterEach((to) => {
  if (window.gtag) {
    window.gtag('config', 'G-C6KY04DMEF', {
      page_path: to.fullPath,
    })
  }

  if (to.path.startsWith('/app')) {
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
