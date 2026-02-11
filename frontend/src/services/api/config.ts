/**
 * API Configuration
 *
 * Centralized configuration for API endpoints and behavior.
 */

// Base URL for API requests (can be overridden by environment)
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

// Feature flags
export const USE_MOCK_DATA = import.meta.env.VITE_USE_MOCK_DATA === 'true'

// Request configuration
export const DEFAULT_TIMEOUT_MS = 30000
export const STREAM_TIMEOUT_MS = 120000

// Endpoints
export const ENDPOINTS = {
    search: '/api/search',
    searchStream: '/api/search/stream',
    searchSources: '/api/search/sources',
    appsSearch: '/api/apps/search',
    reviews: '/api/reviews',
    alerts: '/api/alerts',
    alertsTracking: '/api/alerts/tracking',
    inbox: '/api/inbox',
    inboxUnreadCount: '/api/inbox/unread-count',
    analyticsKeywords: '/api/analytics/keywords',
    analyticsFeatures: '/api/analytics/features',
    engagementOverview: '/api/engagement/overview',
    engagementTimeseries: '/api/engagement/timeseries',
    engagementChannels: '/api/engagement/channels',
    engagementActivity: '/api/engagement/activity',
    engagementEvents: '/api/engagement/events',
    threads: '/api/threads',
} as const
