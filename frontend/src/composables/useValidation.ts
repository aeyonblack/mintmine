import { ref, computed } from 'vue'
import type {
  ValidationResult,
  ValidationState,
  SourceSummary,
  ResearchPlan,
  DataSource,
  KanbanResults,
  KanbanCard,
  ClusterOption,
  ResearchSession,
  ResearchEntry,
} from '@/types/validate'

// All available data sources
export const ALL_DATA_SOURCES: DataSource[] = [
  { id: 'reddit', name: 'Reddit', icon: 'reddit', color: '#FF4500' },
  { id: 'github', name: 'GitHub', icon: 'github', color: '#24292e' },
  { id: 'youtube', name: 'YouTube', icon: 'youtube', color: '#FF0000' },
  { id: 'appstore', name: 'App Store', icon: 'appstore', color: '#0D96F6' },
  { id: 'playstore', name: 'Google Play', icon: 'playstore', color: '#34A853' },
  { id: 'producthunt', name: 'Product Hunt', icon: 'producthunt', color: '#DA552F' },
  { id: 'hackernews', name: 'Hacker News', icon: 'hackernews', color: '#FF6600' },
  { id: 'chrome', name: 'Chrome Web Store', icon: 'chrome', color: '#4285F4' },
]

// All available cluster options (users pick 3-5)
// Aligned with core value props: Pricing, Product Fit, User Demand, Feature Gaps
export const ALL_CLUSTER_OPTIONS: ClusterOption[] = [
  { id: 'user_demand', name: 'User Demand Signals', description: 'People actively seeking solutions', icon: 'Users', color: 'mint' },
  { id: 'feature_gaps', name: 'Feature Gaps', description: 'Missing features in competitors', icon: 'Target', color: 'emerald' },
  { id: 'pricing_complaints', name: 'Pricing Complaints', description: 'Price/value concerns & alternatives', icon: 'DollarSign', color: 'amber' },
  { id: 'switching_reasons', name: 'Why Users Switch', description: 'Deal breakers causing churn', icon: 'ArrowLeftRight', color: 'orange' },
  { id: 'pain_points', name: 'Core Pain Points', description: 'Fundamental problems users face', icon: 'AlertCircle', color: 'red' },
  { id: 'competitor_weaknesses', name: 'Competitor Weaknesses', description: 'What existing tools do poorly', icon: 'TrendingDown', color: 'purple' },
  { id: 'feature_requests', name: 'Feature Requests', description: 'Specific features users want', icon: 'Zap', color: 'blue' },
  { id: 'integration_needs', name: 'Integration Needs', description: 'Third-party tools they need', icon: 'Plug', color: 'cyan' },
  { id: 'ux_friction', name: 'UX Friction', description: 'Usability and experience issues', icon: 'Bug', color: 'pink' },
  { id: 'performance_issues', name: 'Performance Issues', description: 'Speed and reliability problems', icon: 'Gauge', color: 'slate' },
  { id: 'enterprise_blockers', name: 'Enterprise Blockers', description: 'What stops large orgs buying', icon: 'Building', color: 'indigo' },
  { id: 'workarounds', name: 'User Workarounds', description: 'Hacks people use to solve problems', icon: 'Code', color: 'teal' },
]

// Mock data for each cluster type
const MOCK_CLUSTER_DATA: Record<string, KanbanCard[]> = {
  user_demand: [
    {
      id: 'ud1',
      title: 'Need Simple Invoicing Tool',
      summary: 'Freelancers and small agencies actively searching for easy invoicing. Frustrated with complex enterprise tools and spreadsheets.',
      intensity: 'Critical',
      count: 127,
      sources: ['reddit', 'hackernews', 'producthunt'],
      comments: [
        { source: 'reddit', text: 'Anyone know a dead simple invoicing tool? Freshbooks is overkill and expensive for my 2-person shop.', author: 'freelance_dev_42', url: 'https://reddit.com/r/freelance/comments/abc', upvotes: 234, timeAgo: '2d' },
        { source: 'hackernews', text: 'Still using Google Sheets for invoices in 2024. There has to be a better way.', author: 'indie_maker', url: 'https://news.ycombinator.com/item?id=123', upvotes: 189, timeAgo: '4d' },
        { source: 'producthunt', text: 'Would pay $20/mo for invoicing that just works. No bloat, no enterprise BS.', author: 'agency_owner', url: 'https://producthunt.com/posts/xyz/reviews', upvotes: 156, timeAgo: '1w' },
      ]
    },
  ],
  feature_gaps: [
    {
      id: 'f1',
      title: 'No Offline Mode',
      summary: 'Users frustrated about needing constant internet connection for basic features. Lost work during flights and commutes is a major pain point.',
      intensity: 'Critical',
      count: 89,
      sources: ['reddit', 'appstore', 'playstore'],
      comments: [
        { source: 'reddit', text: 'Lost 2 hours of work on a flight because I had no wifi. This is 2024, offline should be standard.', author: 'road_warrior_pm', url: 'https://reddit.com/r/SaaS/comments/abc', upvotes: 234, timeAgo: '2d' },
        { source: 'appstore', text: '1 star until offline works. I commute on the subway daily.', author: 'subway_user', url: 'https://apps.apple.com/review/123', upvotes: 89, timeAgo: '1w' },
        { source: 'playstore', text: 'App is useless without internet. Crashes immediately.', author: 'android_dev_42', url: 'https://play.google.com/review/456', upvotes: 156, timeAgo: '3d' },
        { source: 'reddit', text: 'Tried using it on a train yesterday. Completely non-functional without LTE.', author: 'train_commuter', url: 'https://reddit.com/r/productivity/comments/def', upvotes: 67, timeAgo: '5d' },
        { source: 'hackernews', text: 'As a digital nomad, offline mode is non-negotiable. Moving to Obsidian.', author: 'nomad_dev', url: 'https://news.ycombinator.com/item?id=789', upvotes: 45, timeAgo: '1w' },
      ]
    },
    {
      id: 'f2',
      title: 'No API Access',
      summary: 'Developers want to build integrations but there\'s no public API. Automation workflows are impossible without manual workarounds.',
      intensity: 'High',
      count: 67,
      sources: ['github', 'hackernews', 'reddit'],
      comments: [
        { source: 'github', text: 'Opened this issue 2 years ago. Still waiting for API access. Moving to competitor.', author: 'api_advocate', url: 'https://github.com/issues/123', upvotes: 342, timeAgo: '5d' },
        { source: 'hackernews', text: 'Built my own scraper but it breaks every update. Just give us an API already.', author: 'hacker_news_user', url: 'https://news.ycombinator.com/item?id=456', upvotes: 128, timeAgo: '1w' },
        { source: 'reddit', text: 'The lack of API makes this tool impossible to use in any serious workflow.', author: 'automation_guy', url: 'https://reddit.com/r/devops/comments/ghi', upvotes: 89, timeAgo: '3d' },
      ]
    },
    {
      id: 'f3',
      title: 'Dark Mode Missing',
      summary: 'Users working late nights demand dark mode. Eye strain complaints are widespread, especially among developers.',
      intensity: 'Medium',
      count: 45,
      sources: ['reddit', 'github'],
      comments: [
        { source: 'reddit', text: 'My eyes are bleeding. Please add dark mode. Every other app has it.', author: 'night_owl_dev', url: 'https://reddit.com/r/webdev/comments/jkl', upvotes: 156, timeAgo: '4d' },
        { source: 'github', text: '+1 for dark mode. The white background is painful at night.', author: 'dark_theme_fan', url: 'https://github.com/issues/789', upvotes: 234, timeAgo: '6d' },
      ]
    },
  ],
  pricing_complaints: [
    {
      id: 'p1',
      title: 'Enterprise Pricing for SMB Features',
      summary: 'Small teams can\'t justify $150/user/month for features they\'ll never use. The free-to-enterprise jump is too steep.',
      intensity: 'Critical',
      count: 120,
      sources: ['reddit', 'hackernews', 'producthunt'],
      comments: [
        { source: 'reddit', text: 'We love the tool but $5k/yr just for SSO? That\'s insane for a 3-person team.', author: 'startup_founder', url: 'https://reddit.com/r/startups/comments/mno', upvotes: 456, timeAgo: '2d' },
        { source: 'hackernews', text: 'Classic SaaS pricing trap. Free tier is great, then suddenly $800/mo.', author: 'hn_commenter', url: 'https://news.ycombinator.com/item?id=101', upvotes: 289, timeAgo: '1w' },
        { source: 'producthunt', text: 'Would use this but pricing is a dealbreaker. Back to spreadsheets I guess.', author: 'ph_user', url: 'https://producthunt.com/posts/xyz/reviews', upvotes: 78, timeAgo: '3d' },
        { source: 'reddit', text: 'They clearly don\'t want small business customers. Fine, we\'ll go elsewhere.', author: 'smb_owner', url: 'https://reddit.com/r/smallbusiness/comments/pqr', upvotes: 167, timeAgo: '5d' },
      ]
    },
    {
      id: 'p2',
      title: 'No Monthly Option',
      summary: 'Users want monthly billing but only annual plans are available. Cash flow concerns for early-stage startups.',
      intensity: 'Medium',
      count: 34,
      sources: ['reddit', 'producthunt'],
      comments: [
        { source: 'reddit', text: 'Can\'t commit to annual when we don\'t know if we\'ll exist in 6 months.', author: 'bootstrap_founder', url: 'https://reddit.com/r/SaaS/comments/stu', upvotes: 123, timeAgo: '5d' },
        { source: 'producthunt', text: 'Annual only? Hard pass. Need flexibility.', author: 'indie_maker', url: 'https://producthunt.com/posts/abc/reviews', upvotes: 45, timeAgo: '1w' },
      ]
    },
  ],
  switching_reasons: [
    {
      id: 'sw1',
      title: 'Notion Too Expensive for Individuals',
      summary: 'Solo users and students switching away due to pricing jumps. Free tier limitations forcing them to competitors.',
      intensity: 'Critical',
      count: 156,
      sources: ['reddit', 'hackernews', 'producthunt'],
      comments: [
        { source: 'reddit', text: 'Switched to Obsidian last month. Can\'t justify $10/mo for Notion when all I need is notes.', author: 'notion_refugee', url: 'https://reddit.com/r/productivity/comments/mno', upvotes: 412, timeAgo: '3d' },
        { source: 'hackernews', text: 'They clearly don\'t want individual users anymore. Fine, Obsidian is better anyway.', author: 'indie_writer', url: 'https://news.ycombinator.com/item?id=456', upvotes: 289, timeAgo: '1w' },
      ]
    },
  ],
  pain_points: [
    {
      id: 'pp1',
      title: 'Invoicing Takes Too Long',
      summary: 'Freelancers spending hours on manual invoice creation. Billing friction delaying payments and hurting cash flow.',
      intensity: 'High',
      count: 94,
      sources: ['reddit', 'hackernews'],
      comments: [
        { source: 'reddit', text: 'Spend 2-3 hours every Friday doing invoices. This should take 10 minutes max.', author: 'consultant_life', url: 'https://reddit.com/r/freelance/comments/pqr', upvotes: 298, timeAgo: '4d' },
        { source: 'hackernews', text: 'Invoicing overhead is killing my hourly rate. Need automation desperately.', author: 'contracting_dev', url: 'https://news.ycombinator.com/item?id=789', upvotes: 167, timeAgo: '6d' },
      ]
    },
  ],
  competitor_weaknesses: [
    {
      id: 'cw1',
      title: 'Stripe Too Complex for Simple Use Cases',
      summary: 'Users overwhelmed by Stripe\'s complexity when they just need basic payments. Looking for simpler alternatives.',
      intensity: 'High',
      count: 103,
      sources: ['reddit', 'github', 'hackernews'],
      comments: [
        { source: 'reddit', text: 'All I want is a "pay me" button. Stripe makes me feel like I need a CS degree.', author: 'simple_merchant', url: 'https://reddit.com/r/ecommerce/comments/stu', upvotes: 234, timeAgo: '5d' },
        { source: 'hackernews', text: 'Stripe is amazing for complex use cases. Overkill if you just want one-off payments.', author: 'payment_seeker', url: 'https://news.ycombinator.com/item?id=234', upvotes: 178, timeAgo: '1w' },
      ]
    },
  ],
  feature_requests: [
    {
      id: 'fr1',
      title: 'Recurring Invoice Automation',
      summary: 'Users want set-it-and-forget-it recurring billing. Manual monthly invoicing is tedious for retainer clients.',
      intensity: 'High',
      count: 87,
      sources: ['reddit', 'producthunt'],
      comments: [
        { source: 'reddit', text: 'Have 15 retainer clients. Manually sending invoices each month is soul-crushing.', author: 'agency_founder', url: 'https://reddit.com/r/freelance/comments/vwx', upvotes: 189, timeAgo: '2d' },
        { source: 'producthunt', text: 'Would switch today if you had recurring invoices. This is table stakes.', author: 'ph_user_123', url: 'https://producthunt.com/posts/abc/reviews', upvotes: 124, timeAgo: '4d' },
      ]
    },
  ],
  integration_needs: [
    {
      id: 'b1',
      title: 'Sync Issues with External Services',
      summary: 'Stripe integration broken, calendar sync fails randomly. Data not syncing properly causes billing issues.',
      intensity: 'Critical',
      count: 78,
      sources: ['github', 'reddit', 'appstore'],
      comments: [
        { source: 'github', text: 'Stripe webhooks failing silently. Lost $2k in revenue before noticing.', author: 'stripe_integration_pain', url: 'https://github.com/issues/456', upvotes: 189, timeAgo: '1d' },
        { source: 'reddit', text: 'Calendar sync broke last week. My whole team missed meetings.', author: 'calendar_disaster', url: 'https://reddit.com/r/productivity/comments/vwx', upvotes: 234, timeAgo: '3d' },
        { source: 'appstore', text: 'Nothing syncs. Paid for premium but it\'s useless.', author: 'ios_user_angry', url: 'https://apps.apple.com/review/789', upvotes: 67, timeAgo: '2d' },
      ]
    },
    {
      id: 'b2',
      title: 'Mobile App Crashes',
      summary: 'App crashes on launch for certain devices. Pixel and Samsung users most affected after recent update.',
      intensity: 'High',
      count: 56,
      sources: ['playstore', 'reddit'],
      comments: [
        { source: 'playstore', text: '1 star. Won\'t even open on my Pixel 7. Worked fine before update.', author: 'pixel_user', url: 'https://play.google.com/review/101', upvotes: 234, timeAgo: '1d' },
        { source: 'reddit', text: 'Samsung S23 here. Crashes immediately. Rolling back to old version.', author: 'samsung_fan', url: 'https://reddit.com/r/android/comments/yza', upvotes: 178, timeAgo: '2d' },
      ]
    },
  ],
  ux_friction: [
    {
      id: 'ux1',
      title: 'Confusing Navigation',
      summary: 'Users struggling to find basic features. Poor information architecture causing frustration and abandonment.',
      intensity: 'Medium',
      count: 56,
      sources: ['appstore', 'playstore', 'reddit'],
      comments: [
        { source: 'appstore', text: 'Took me 10 minutes to figure out how to create a new project. UI is confusing.', author: 'mobile_user_99', url: 'https://apps.apple.com/review/456', upvotes: 89, timeAgo: '3d' },
        { source: 'reddit', text: 'The settings menu is a nightmare. Everything is buried 3 levels deep.', author: 'frustrated_user', url: 'https://reddit.com/r/webdev/comments/yza', upvotes: 134, timeAgo: '5d' },
      ]
    },
  ],
  performance_issues: [
    {
      id: 'perf1',
      title: 'Slow Performance with Large Data',
      summary: 'Application becomes unusable with datasets over 1000 entries. Loading times exceed 10 seconds.',
      intensity: 'Critical',
      count: 92,
      sources: ['reddit', 'github', 'hackernews'],
      comments: [
        { source: 'reddit', text: 'Takes 15 seconds to load my dashboard. Only 2000 entries. Obsidian handles 10x that instantly.', author: 'performance_matters', url: 'https://reddit.com/r/productivity/comments/bcd', upvotes: 345, timeAgo: '4d' },
        { source: 'github', text: 'Memory leak confirmed. Watch your RAM usage spike over time.', author: 'memory_debugger', url: 'https://github.com/issues/234', upvotes: 189, timeAgo: '1w' },
        { source: 'hackernews', text: 'Did they hire anyone who knows how to optimize? This is embarrassing.', author: 'perf_engineer', url: 'https://news.ycombinator.com/item?id=567', upvotes: 267, timeAgo: '3d' },
      ]
    },
  ],
  integrations: [
    {
      id: 'int1',
      title: 'No Slack Integration',
      summary: 'Users want notifications and actions in Slack. Current workflow requires constant app switching.',
      intensity: 'High',
      count: 78,
      sources: ['reddit', 'producthunt', 'github'],
      comments: [
        { source: 'reddit', text: 'How is there no Slack integration in 2024? This is table stakes.', author: 'slack_user', url: 'https://reddit.com/r/slack/comments/efg', upvotes: 234, timeAgo: '3d' },
        { source: 'producthunt', text: 'Would be 5 stars with Slack. Currently 3.', author: 'integration_lover', url: 'https://producthunt.com/posts/xyz/reviews', upvotes: 89, timeAgo: '1w' },
      ]
    },
  ],
  support: [
    {
      id: 'sup1',
      title: 'Slow Support Response',
      summary: 'Support tickets take 5+ days to get first response. Critical issues left unresolved for weeks.',
      intensity: 'High',
      count: 65,
      sources: ['reddit', 'appstore', 'playstore'],
      comments: [
        { source: 'reddit', text: 'Been waiting 2 weeks for a response on a billing issue. This is unacceptable.', author: 'frustrated_customer', url: 'https://reddit.com/r/SaaS/comments/hij', upvotes: 178, timeAgo: '2d' },
        { source: 'appstore', text: 'Support is non-existent. Don\'t expect help if something breaks.', author: 'ios_reviewer', url: 'https://apps.apple.com/review/456', upvotes: 89, timeAgo: '5d' },
      ]
    },
  ],
  mobile: [
    {
      id: 'mob1',
      title: 'Mobile App Missing Core Features',
      summary: 'Desktop features not available on mobile. Users can\'t complete workflows on the go.',
      intensity: 'Critical',
      count: 87,
      sources: ['appstore', 'playstore', 'reddit'],
      comments: [
        { source: 'appstore', text: 'The mobile app is basically useless. Can\'t edit anything, only view.', author: 'mobile_worker', url: 'https://apps.apple.com/review/234', upvotes: 312, timeAgo: '1d' },
        { source: 'playstore', text: 'Why even have a mobile app if it can\'t do 90% of what the web app does?', author: 'android_user_123', url: 'https://play.google.com/review/567', upvotes: 245, timeAgo: '3d' },
      ]
    },
  ],
  security: [
    {
      id: 'sec1',
      title: 'No 2FA Support',
      summary: 'Security-conscious users worried about account safety. Enterprise customers require 2FA for compliance.',
      intensity: 'High',
      count: 54,
      sources: ['github', 'reddit', 'hackernews'],
      comments: [
        { source: 'github', text: 'How is 2FA not implemented yet? This is a security nightmare.', author: 'security_engineer', url: 'https://github.com/issues/890', upvotes: 267, timeAgo: '1w' },
        { source: 'hackernews', text: 'No 2FA = instant no for any company with a security policy.', author: 'infosec_pro', url: 'https://news.ycombinator.com/item?id=234', upvotes: 189, timeAgo: '5d' },
      ]
    },
  ],
  onboarding: [
    {
      id: 'onb1',
      title: 'Confusing Initial Setup',
      summary: 'New users struggle with complex configuration. Drop-off rate high during first 24 hours.',
      intensity: 'Medium',
      count: 43,
      sources: ['reddit', 'producthunt'],
      comments: [
        { source: 'reddit', text: 'Gave up after 30 minutes trying to figure out the initial setup. Not intuitive at all.', author: 'new_user_confused', url: 'https://reddit.com/r/SaaS/comments/klm', upvotes: 145, timeAgo: '4d' },
        { source: 'producthunt', text: 'Cool product but the learning curve is too steep. Need better onboarding.', author: 'ph_reviewer', url: 'https://producthunt.com/posts/abc/reviews', upvotes: 67, timeAgo: '1w' },
      ]
    },
  ],
  competitors: [
    {
      id: 'comp1',
      title: 'Notion Does It Better',
      summary: 'Users comparing unfavorably to Notion. Specific features missing that competitors offer.',
      intensity: 'High',
      count: 71,
      sources: ['reddit', 'hackernews', 'producthunt'],
      comments: [
        { source: 'reddit', text: 'Switched to Notion last month. Can\'t believe I paid for this when Notion is free.', author: 'notion_convert', url: 'https://reddit.com/r/productivity/comments/nop', upvotes: 289, timeAgo: '2d' },
        { source: 'hackernews', text: 'Notion, Obsidian, and even Apple Notes are better options at this point.', author: 'tool_reviewer', url: 'https://news.ycombinator.com/item?id=345', upvotes: 178, timeAgo: '5d' },
      ]
    },
  ],
  enterprise_blockers: [
    {
      id: 'ent1',
      title: 'No SSO/SAML Support',
      summary: 'Enterprise customers blocked by lack of SSO. IT teams can\'t approve without proper identity management.',
      intensity: 'Critical',
      count: 89,
      sources: ['github', 'reddit'],
      comments: [
        { source: 'github', text: 'We want to deploy to 500 users but can\'t without SAML SSO. Please prioritize.', author: 'enterprise_it', url: 'https://github.com/issues/567', upvotes: 456, timeAgo: '1d' },
        { source: 'reddit', text: 'Got rejected by our security team due to no SSO. Bummer because the product is great otherwise.', author: 'corp_user', url: 'https://reddit.com/r/sysadmin/comments/qrs', upvotes: 234, timeAgo: '3d' },
      ]
    },
  ],
  workarounds: [
    {
      id: 'wa1',
      title: 'Manual Zapier Flows for Basic Tasks',
      summary: 'Users building complex Zapier workflows to compensate for missing features. Indicates strong demand for native automation.',
      intensity: 'High',
      count: 73,
      sources: ['reddit', 'github', 'hackernews'],
      comments: [
        { source: 'reddit', text: 'Built a 12-step Zap just to sync data between tools. This should be one click.', author: 'automation_hacker', url: 'https://reddit.com/r/nocode/comments/bcd', upvotes: 198, timeAgo: '4d' },
        { source: 'hackernews', text: 'Spending $50/mo on Zapier to make this tool work with my stack. Just build integrations!', author: 'integration_pain', url: 'https://news.ycombinator.com/item?id=890', upvotes: 145, timeAgo: '1w' },
      ]
    },
  ],
}

// Original mock data (kept for backward compatibility)
const MOCK_RESULTS: Record<string, ValidationResult> = {
  default: {
    query: '',
    demandScore: 87,
    demandLabel: 'High Demand',
    sources: [
      { name: 'r/SaaS', count: 47, icon: 'reddit' },
      { name: 'r/startups', count: 32, icon: 'reddit' },
      { name: 'r/Entrepreneur', count: 28, icon: 'reddit' },
      { name: 'r/smallbusiness', count: 19, icon: 'reddit' },
    ],
    signals: [],
    painPoints: [],
    opportunities: [],
    summary: 'Strong demand for simple, affordable tools. Users frustrated with complexity and pricing.',
    kanban: {},
    selectedClusters: [],
  },
}

// Extract keywords from query for research plan
function extractKeywords(query: string): string[] {
  const words = query.toLowerCase().split(/\s+/)
  const stopWords = ['a', 'an', 'the', 'for', 'and', 'or', 'but', 'is', 'are', 'was', 'were', 'to', 'of', 'in', 'on', 'at']
  const keywords = words.filter(w => w.length > 2 && !stopWords.includes(w))
  keywords.push('alternative', 'issues', 'complaints', 'frustration')
  return [...new Set(keywords)].slice(0, 6)
}

// Generate context based on query
function generateContext(query: string): string {
  const queryLower = query.toLowerCase()
  if (queryLower.includes('alternative') || queryLower.includes('competitor')) {
    return `Finding competitive gaps and user frustrations with existing ${query.replace(/alternative|competitor/gi, '').trim()} solutions.`
  }
  if (queryLower.includes('saas') || queryLower.includes('tool') || queryLower.includes('app')) {
    return `Analyzing market demand and pain points for ${query}. Looking for underserved user needs.`
  }
  return `Researching user feedback and market signals for "${query}" to identify opportunities and validate demand.`
}

export function useValidation() {
  // Multi-session management
  const sessions = ref<ResearchSession[]>([])
  const activeSessionId = ref<string | null>(null)
  const canvasOpen = ref(false)

  // Legacy refs for backward compatibility (will be removed)
  const state = ref<ValidationState>('idle')
  const query = ref('')
  const result = ref<ValidationResult | null>(null)
  const scanProgress = ref(0)
  const currentSource = ref('')
  const scanSources = ref<SourceSummary[]>([])
  const selectedSources = ref<string[]>(['reddit'])
  const selectedClusters = ref<string[]>([])
  const researchPlan = ref<ResearchPlan | null>(null)

  const isScanning = computed(() => state.value === 'scanning')
  const hasResults = computed(() => state.value === 'results')
  const isPlanning = computed(() => state.value === 'planning')

  // Generate research plan and move to planning state
  function generatePlan(searchQuery: string) {
    query.value = searchQuery
    researchPlan.value = {
      context: generateContext(searchQuery),
      keywords: extractKeywords(searchQuery),
      suggestedSources: ['reddit', 'github', 'hackernews'],
    }
    selectedSources.value = [...researchPlan.value.suggestedSources]
    selectedClusters.value = []
    state.value = 'planning'
  }

  // Update selected sources
  function setSelectedSources(sources: string[]) {
    selectedSources.value = sources
  }

  // Update selected clusters
  function setSelectedClusters(clusters: string[]) {
    selectedClusters.value = clusters
  }

  // Cancel planning and return to idle
  function cancelPlan() {
    state.value = 'idle'
    query.value = ''
    researchPlan.value = null
    selectedSources.value = ['reddit']
    selectedClusters.value = []
  }

  // Execute the research plan (start scanning)
  async function executePlan() {
    state.value = 'scanning'
    scanProgress.value = 0
    scanSources.value = []

    // Build sources list based on selected sources
    const sourcesToScan: SourceSummary[] = selectedSources.value.map(sourceId => {
      const source = ALL_DATA_SOURCES.find(s => s.id === sourceId)
      return {
        name: source?.name || sourceId,
        count: 0,
        icon: sourceId,
      }
    })

    // Simulate scanning each source
    for (let i = 0; i < sourcesToScan.length; i++) {
      const source = sourcesToScan[i]!
      currentSource.value = source.name
      await new Promise(resolve => setTimeout(resolve, 600))

      source.count = Math.floor(Math.random() * 40) + 15
      scanSources.value = [...sourcesToScan.slice(0, i + 1)]
      scanProgress.value = ((i + 1) / sourcesToScan.length) * 100
    }

    // Wait for "analysis"
    currentSource.value = 'Analyzing with AI...'
    await new Promise(resolve => setTimeout(resolve, 800))

    // Build kanban results based on selected clusters
    const kanban: KanbanResults = {}
    for (const clusterId of selectedClusters.value) {
      kanban[clusterId] = MOCK_CLUSTER_DATA[clusterId] || []
    }

    // Build result
    const baseResult = MOCK_RESULTS.default!
    const mockResult: ValidationResult = {
      query: query.value,
      demandScore: baseResult.demandScore,
      demandLabel: baseResult.demandLabel,
      sources: scanSources.value,
      signals: baseResult.signals,
      painPoints: baseResult.painPoints,
      opportunities: baseResult.opportunities,
      summary: baseResult.summary,
      kanban,
      selectedClusters: [...selectedClusters.value],
    }

    result.value = mockResult
    state.value = 'results'
  }

  // Legacy validate function - now goes through planning first
  async function validate(searchQuery: string) {
    generatePlan(searchQuery)
  }

  function reset() {
    state.value = 'idle'
    query.value = ''
    result.value = null
    scanProgress.value = 0
    scanSources.value = []
    currentSource.value = ''
    researchPlan.value = null
    selectedSources.value = ['reddit']
    selectedClusters.value = []
  }

  // === Multi-Session Functions ===
  const activeSession = computed(() => {
    if (!activeSessionId.value) return null
    return sessions.value.find(s => s.id === activeSessionId.value) || null
  })

  // Get the active entry from the active session
  const activeEntry = computed(() => {
    if (!activeSession.value) return null
    return activeSession.value.entries.find(e => e.id === activeSession.value?.activeEntryId) || null
  })

  // Create a new research entry
  function createEntry(searchQuery: string, projectContext?: string): ResearchEntry {
    const entryId = `entry-${Date.now()}`

    let context = generateContext(searchQuery)
    if (projectContext) {
      context = `Project Context: ${projectContext}\n\n${context}`
    }

    const plan = {
      context,
      keywords: extractKeywords(searchQuery),
      suggestedSources: ['reddit', 'github', 'hackernews'],
    }

    return {
      id: entryId,
      query: searchQuery,
      state: 'planning',
      plan,
      result: null,
      selectedSources: [...plan.suggestedSources],
      selectedClusters: ['user_demand', 'feature_gaps', 'pricing_complaints'],
      selectedTimePeriod: 'last_year',
      scanProgress: 0,
      scanSources: [],
      currentSource: '',
      createdAt: Date.now(),
    }
  }

  // Create a new session with the first entry
  function createSession(searchQuery: string, projectId?: string, projectContext?: string): ResearchSession {
    const sessionId = `session-${Date.now()}`
    const entry = createEntry(searchQuery, projectContext)

    const session: ResearchSession = {
      id: sessionId,
      entries: [entry],
      activeEntryId: entry.id,
      createdAt: Date.now(),
      projectId,
    }

    sessions.value.unshift(session)
    activeSessionId.value = sessionId
    canvasOpen.value = true

    return session
  }

  // Add a new entry to an existing session
  function addEntryToSession(sessionId: string, searchQuery: string, projectContext?: string): ResearchEntry | null {
    const sessionIndex = sessions.value.findIndex(s => s.id === sessionId)
    if (sessionIndex === -1) return null

    const entry = createEntry(searchQuery, projectContext)
    sessions.value[sessionIndex]!.entries.unshift(entry)
    sessions.value[sessionIndex]!.activeEntryId = entry.id
    canvasOpen.value = true

    return entry
  }

  // Update an entry within a session
  function updateEntry(sessionId: string, entryId: string, updates: Partial<ResearchEntry>) {
    const sessionIndex = sessions.value.findIndex(s => s.id === sessionId)
    if (sessionIndex === -1) return

    const entryIndex = sessions.value[sessionIndex]!.entries.findIndex(e => e.id === entryId)
    if (entryIndex === -1) return

    sessions.value[sessionIndex]!.entries[entryIndex] = {
      ...sessions.value[sessionIndex]!.entries[entryIndex]!,
      ...updates,
    }
  }

  // Set active entry within a session
  function setActiveEntry(sessionId: string, entryId: string) {
    const sessionIndex = sessions.value.findIndex(s => s.id === sessionId)
    if (sessionIndex !== -1) {
      sessions.value[sessionIndex]!.activeEntryId = entryId
      canvasOpen.value = true
    }
  }

  function setActiveSession(sessionId: string) {
    activeSessionId.value = sessionId
    // Also open canvas if session has an active entry
    const session = sessions.value.find(s => s.id === sessionId)
    if (session?.activeEntryId) {
      canvasOpen.value = true
    }
  }

  // Close canvas but keep session active
  function closeCanvas() {
    canvasOpen.value = false
    // Don't clear activeSessionId - keep the session context
  }

  // Clear the current session entirely (for "New Research")
  function clearSession() {
    canvasOpen.value = false
    activeSessionId.value = null
  }

  async function executeEntryPlan(sessionId: string, entryId: string) {
    const session = sessions.value.find(s => s.id === sessionId)
    if (!session) return

    const entry = session.entries.find(e => e.id === entryId)
    if (!entry) return

    // Update to scanning state
    updateEntry(sessionId, entryId, { state: 'scanning', scanProgress: 0, scanSources: [] })

    // Build sources list
    const sourcesToScan: SourceSummary[] = entry.selectedSources.map(sourceId => {
      const source = ALL_DATA_SOURCES.find(s => s.id === sourceId)
      return {
        name: source?.name || sourceId,
        count: 0,
        icon: sourceId,
      }
    })

    // Simulate scanning
    for (let i = 0; i < sourcesToScan.length; i++) {
      const source = sourcesToScan[i]!
      updateEntry(sessionId, entryId, { currentSource: source.name })
      await new Promise(resolve => setTimeout(resolve, 600))

      source.count = Math.floor(Math.random() * 40) + 15
      const updatedScanSources = [...sourcesToScan.slice(0, i + 1)]
      const progress = ((i + 1) / sourcesToScan.length) * 100

      updateEntry(sessionId, entryId, {
        scanSources: updatedScanSources,
        scanProgress: progress,
      })
    }

    // Analysis phase
    updateEntry(sessionId, entryId, { currentSource: 'Analyzing with AI...' })
    await new Promise(resolve => setTimeout(resolve, 800))

    // Build results
    const kanban: KanbanResults = {}
    for (const clusterId of entry.selectedClusters) {
      kanban[clusterId] = MOCK_CLUSTER_DATA[clusterId] || []
    }

    const mockResult: ValidationResult = {
      query: entry.query,
      demandScore: 87,
      demandLabel: 'High Demand',
      sources: entry.scanSources,
      signals: [],
      painPoints: [],
      opportunities: [],
      summary: 'Strong demand for simple, affordable tools. Users frustrated with complexity and pricing.',
      kanban,
      selectedClusters: [...entry.selectedClusters],
    }

    updateEntry(sessionId, entryId, {
      state: 'results',
      result: mockResult,
    })
  }

  // Wrapper that works with both old and new system
  async function validateQuery(searchQuery: string) {
    const session = createSession(searchQuery)
    if (session.activeEntryId) {
      await executeEntryPlan(session.id, session.activeEntryId)
    }
  }

  return {
    // Multi-session state
    sessions,
    activeSessionId,
    activeSession,
    activeEntry,
    canvasOpen,
    // Multi-session actions
    validateQuery,
    createSession,
    addEntryToSession,
    updateEntry,
    setActiveSession,
    setActiveEntry,
    closeCanvas,
    clearSession,
    executeEntryPlan,

    // Legacy state (for backward compatibility)
    state,
    query,
    result,
    scanProgress,
    scanSources,
    currentSource,
    selectedSources,
    selectedClusters,
    researchPlan,
    // Legacy computed
    isScanning,
    hasResults,
    isPlanning,
    // Legacy actions
    validate,
    generatePlan,
    executePlan,
    cancelPlan,
    setSelectedSources,
    setSelectedClusters,
    reset,
  }
}
