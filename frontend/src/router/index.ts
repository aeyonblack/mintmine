import { createRouter, createWebHistory } from 'vue-router'
import LandingView from '../views/LandingView.vue'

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
      path: '/v1',
      name: 'landing-variant-a',
      component: () => import('../views/LandingViewVariantA.vue'),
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
      path: '/validate',
      name: 'validate',
      component: () => import('../views/validate/ValidateView.vue'),
    },
    {
      path: '/privacy',
      name: 'privacy',
      component: () => import('../views/PrivacyView.vue'),
    },
    {
      path: '/terms',
      name: 'terms',
      component: () => import('../views/TermsView.vue'),
    },
    {
      path: '/refund',
      name: 'refund',
      component: () => import('../views/RefundView.vue'),
    },
  ],
  scrollBehavior() {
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
})

export default router
