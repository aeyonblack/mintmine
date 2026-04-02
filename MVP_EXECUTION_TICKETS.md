# MintMine MVP Execution Tickets

Last updated: 2026-03-06

## Provider recommendations

### Payments / billing (SaaS subscriptions)

Primary (your choice):
- Lemon Squeezy (MoR + webhook-driven subscriptions)
  - Docs: [Webhooks](https://docs.lemonsqueezy.com/help/webhooks), [API webhooks object](https://docs.lemonsqueezy.com/api/webhooks), [Merchant of Record](https://www.lemonsqueezy.com/reporting/merchant-of-record), [Pricing](https://www.lemonsqueezy.com/pricing)

Alternatives (3+):
- Stripe Billing
  - Docs: [Subscriptions](https://docs.stripe.com/subscriptions), [Subscription webhooks](https://docs.stripe.com/billing/subscriptions/webhooks)
- Paddle Billing (MoR)
  - Docs: [Subscriptions overview](https://developer.paddle.com/api-reference/subscriptions/overview), [Provision with webhooks](https://developer.paddle.com/build/subscriptions/provision-access-webhooks), [Verify webhook signatures](https://developer.paddle.com/webhooks/signature-verification)
- Chargebee
  - Docs: [Subscriptions API](https://apidocs.chargebee.com/docs/api/subscriptions)
- Polar (for developer-focused SaaS)
  - Docs: [Customer portal](https://docs.polar.sh/documentation/features/customer-portal)

Decision note:
- If minimizing tax/compliance burden is priority, keep MoR path (Lemon Squeezy/Paddle).
- If maximum custom billing flexibility is priority, Stripe Billing is strongest.

### Reverse proxy / scraping egress

Primary:
- Bright Data
  - Managed residential/datacenter proxy network with sticky sessions, browser support, and mature routing controls.

Alternatives (3+):
- Oxylabs
  - Strong enterprise proxy network and geo routing.
- Decodo (Smartproxy)
  - Good operator UX and lower-friction setup for MVP teams.
- ScrapingBee
  - Simpler API-driven approach if the team prefers a managed scraping abstraction over raw proxy controls.
- ZenRows
  - Anti-bot focused option for browser-heavy or protected targets.

Decision note:
- Use a managed provider for MVP rather than operating a self-managed proxy fleet.
- Bright Data is the recommended default because this codebase mixes `httpx`, third-party scraping libraries, and Playwright browser automation.

### Load testing

Primary:
- `k6`
  - Strong fit for HTTP API concurrency testing, CI scripting, and saved performance reports.

Alternatives (3+):
- Locust
  - Python-native and flexible for custom user-behavior flows.
- Artillery
  - Good JavaScript-based load scripting.
- Gatling
  - Mature JVM-based option for larger perf programs.

Decision note:
- Use `k6` for MVP because the core launch questions are HTTP/API concurrency, quota behavior, and rate-limit resilience.

### Feature flags / entitlement control

MVP default:
- Internal DB-backed feature flags and plan entitlements in the backend.

Later alternatives:
- PostHog
- LaunchDarkly
- Unleash
- Statsig

Decision note:
- Do not add a third-party feature flag service for MVP. Keep plan enforcement and overrides authoritative in the backend data model.

### Authentication (MVP: Google OAuth only)

MVP decision:
- Use only Google OAuth for both account creation and sign-in.
- No email/password or magic-link auth path in MVP UI/API.

Recommended shortlist (Google social auth):
- Supabase Auth
  - Docs: [Google auth](https://supabase.com/docs/guides/auth/social-login/auth-google)
- Clerk
  - Docs: [Google social connection](https://clerk.com/docs/guides/configure/auth-strategies/social-connections/google)
- Auth0
  - Docs: [Social identity providers](https://auth0.com/docs/authenticate/identity-providers/social-identity-providers)
- Firebase Auth
  - Docs: [Google sign-in](https://firebase.google.com/docs/auth)

Recommended choice for this repo:
- Supabase Auth (best fit with current codebase already using Supabase SDK in frontend).

Post-MVP expansion path:
- Add email/passwordless as optional secondary providers behind feature flags.

### Product analytics providers

- PostHog (open-source option + strong product engineering workflow)
  - Docs: [Capture events](https://posthog.com/docs/product-analytics/capture-events)
- Mixpanel
  - Docs: [Quickstart](https://docs.mixpanel.com/docs/quickstart), [Developer portal](https://mixpanel.com/developer/)
- Amplitude
  - Docs: [HTTP V2 API](https://amplitude.com/docs/apis/analytics/http-v2)
- Plausible (lighter analytics; web-focused)
  - Docs: [Stats API](https://plausible.io/docs/stats-api)

---

## Program milestones and order

### Phase 1 (P0): Security + auth foundation
1. MVP-001 -> MVP-002 -> MVP-009 -> MVP-006 -> MVP-007 -> MVP-008 -> MVP-003 -> MVP-004 -> MVP-005
2. Exit criteria:
   - No default global user fallback.
   - First Google sign-in creates internal app account exactly once (idempotent provisioning).
   - Public `/login` route exists with production login UX.
   - Google-only auth entrypoint is the only enabled MVP login method.
   - First-time users complete onboarding before reaching protected app routes.
   - Route redirect matrix is enforced for unauthenticated, onboarding-incomplete, and active users.
   - All protected endpoints require verified identity.
   - Multi-user isolation proven in tests.

### Phase 2 (P0): Billing and entitlement enforcement
1. MVP-101 -> MVP-102 -> MVP-103 -> MVP-104 -> MVP-105 -> MVP-106
2. Exit criteria:
   - Successful hosted checkout flow for Builder and Pro.
   - Webhook-backed subscription state drives access control.
   - Billing gate, entitlements, and quotas are enforced by backend policy.
   - Billing settings page reflects live subscription, invoices, and usage data.

### Phase 3 (P0): Reverse proxy + rate-limit resilience
1. MVP-401 -> MVP-402 -> MVP-403 -> MVP-404
2. Exit criteria:
   - All source traffic uses a shared outbound egress layer.
   - Managed proxy routing is configurable per source.
   - Source retries, fallback behavior, and observability are in place.

### Phase 4 (P0): Load testing + launch gate
1. MVP-501 -> MVP-502 -> MVP-503
2. Exit criteria:
   - Concurrency matrix completed for 50/100/150/200 users.
   - No user-visible backend `429` responses at the approved launch envelope.
   - Final safe concurrency settings are documented.

### Phase 5 (P0): Landing page finalization
1. MVP-601 -> MVP-602 -> MVP-603
2. Exit criteria:
   - Landing screenshots come from the real product.
   - Pricing, signup, and billing flows are consistent with the live app.
   - Unsupported MVP claims are removed from public marketing pages.

---

## Tickets

## EPIC A: Auth + Identity

### Auth requirements deep dive (Google-only MVP)
- Auth provider and trust boundary:
  - Supabase Auth is the IdP; backend is still the authorization gate.
  - Frontend manages OAuth initiation/session UX only; backend verifies JWT on every protected API.
- Account creation model:
  - "Sign up" and "sign in" are unified under Google OAuth.
  - First successful Google callback must provision internal app user records.
  - Provisioning must be idempotent and safe under concurrent first-login requests.
- Required auth routes:
  - Public: `/login`
  - OAuth callback handling route: `/auth/callback`
  - Onboarding-gated: `/onboarding`
  - Protected app routes: `/app/*`, `/settings/*`
- Required backend contracts:
  - `GET /api/auth/me`: verify token, create user if missing, return app user + onboarding state + plan/entitlements.
  - Existing protected APIs must reject missing/invalid tokens with 401.
- Required data model and constraints:
  - `users.auth_user_id` unique (maps to Supabase `sub`).
  - `user_identities` unique on (`provider`, `provider_user_id`) to support future multi-provider linking.
  - `users.onboarding_status` persisted for redirect and guard logic.
- MVP safety controls:
  - Redirect `next` allowlist to block open redirects.
  - Optional Google-domain allowlist flag for closed beta.
  - Explicit disabled-user state (blocked account returns clear UI state).
- Still to be created (auth work not yet implemented in codebase):
  - Frontend `auth` store with startup session hydration and API token attachment.
  - `/login` page (Google-only), callback handling, and deterministic error views.
  - Global route guard + redirect matrix by auth/onboarding state.
  - Internal user provisioning endpoint/logic and onboarding state persistence.
  - Integration/e2e coverage for first-time signup, repeat login, deep-link redirects, and blocked user.

### MVP-001 Replace fallback identity with verified auth context
- Priority: P0
- Depends on: none
- Scope:
  - Remove `mvp_default` user fallback behavior.
  - Require JWT/Bearer auth for all app endpoints under `/api/*` except health and public docs.
  - Introduce auth middleware/dependency that verifies token, extracts user_id, and passes tenant context.
- Implementation:
  - New auth module: token validation, issuer/audience checks, clock skew handling.
  - Replace `resolve_user_context()` usage with verified principal.
  - Add explicit allowlist for public endpoints.
- Acceptance criteria:
  - Requests without valid token to protected endpoints return 401.
  - Requests with token from user A cannot access user B records.
  - No hard-coded default UUID path remains.
- Test strategy:
  - Unit: token validation (valid, expired, wrong aud, wrong iss, malformed).
  - Integration: protected endpoint matrix (authorized/unauthorized).
  - Security: tampered token and replay attempts.

### MVP-002 Implement Supabase Auth in frontend (Google OAuth only)
- Priority: P0
- Depends on: MVP-001
- Scope:
  - Add auth flows: Google OAuth sign-in/sign-up and sign-out.
  - Disable/hide email/password and magic-link auth in MVP.
  - Store session using Supabase client and attach bearer token to API requests.
- Implementation:
  - Create `auth` store/composable.
  - OAuth callback handling (`/auth/callback`), token refresh, and logout cleanup.
  - Add frontend feature-flag guard so only Google provider renders in MVP.
  - Replace mocked user data in layout and search greeting with authenticated profile data.
- Acceptance criteria:
  - New user can create account by completing Google OAuth.
  - Returning user can log in via Google with existing account mapping.
  - No email/password entrypoints are exposed in MVP UI.
  - Token is attached automatically on API calls and refreshes correctly.
- Test strategy:
  - Unit: auth store transitions and token attachment.
  - Component: Google login/logout UI state and provider error states.
  - E2E: first-time Google signup and returning-login API-authenticated page load.

### MVP-009 Internal account provisioning from Google identity
- Priority: P0
- Depends on: MVP-001, MVP-002
- Scope:
  - Implement deterministic internal account creation tied to Google identity.
  - Ensure each Google-authenticated user has exactly one internal app user record.
  - Persist profile basics and onboarding status at provisioning time.
- Implementation:
  - Create/extend user schema with unique `auth_user_id` and onboarding fields.
  - Add `user_identities` table for provider mapping (`google`, provider user id, email snapshot).
  - Implement/extend `GET /api/auth/me` to:
    - verify JWT
    - upsert internal user by `auth_user_id`
    - return user profile + onboarding status + account state
  - Add account-state handling (`active`, `disabled`) for access decisions.
  - Add optional `AUTH_GOOGLE_DOMAIN_ALLOWLIST` config for closed-beta signups.
- Acceptance criteria:
  - First successful Google auth creates one internal user record and returns stable user id.
  - Concurrent first-login requests do not create duplicate users.
  - Disabled users receive denied access with clear frontend handling.
- Test strategy:
  - Unit: claim-to-user mapping and account-state resolution.
  - Integration: idempotent upsert under concurrent requests.
  - E2E: first login provisions user; repeat login reuses same user.

### MVP-006 Public `/login` route and auth entrypoint UX
- Priority: P0
- Depends on: MVP-002, MVP-009
- Scope:
  - Add public `/login` route outside authenticated app shell.
  - Build Google-only login page for MVP.
  - Support deep-link continuation with safe `next` parameter handling.
- Implementation:
  - New route and view (`/login`) with explicit `meta: { auth: "public-only" }`.
  - Add primary CTA: `Continue with Google`.
  - Parse and sanitize `next` query param against an internal allowlist to prevent open redirect.
  - Show deterministic error states for provider failure, callback failure, and blocked account.
  - Add analytics events for login start, success, and failure reason class.
- Acceptance criteria:
  - Unauthenticated users can always access `/login`.
  - Authenticated users visiting `/login` are redirected to default app landing (`/app`) or valid `next`.
  - Accessing protected route while logged out redirects to `/login?next=<requested-path>`.
  - Login page contains no email/password controls in MVP.
- Test strategy:
  - Unit: `next` param sanitizer and redirect resolver.
  - Component: Google-only rendering and error state handling.
  - E2E: protected deep-link -> login -> return to original route.

### MVP-007 First-time onboarding flow and user bootstrap
- Priority: P0
- Depends on: MVP-006, MVP-009
- Scope:
  - Add first-login onboarding flow at `/onboarding` for authenticated users.
  - Bootstrap core user records and preferences required by dashboard/search.
  - Track onboarding completion state and resume support.
- Implementation:
  - Add onboarding state fields (`onboarding_status`, `onboarding_completed_at`) on user/profile model.
  - Create onboarding API endpoints for read/update/complete operations.
  - Implement multi-step onboarding UI:
    - Profile basics.
    - Core use case/preferences.
    - Optional first integration/channel setup.
  - Make onboarding submissions idempotent so refresh/retry is safe.
- Acceptance criteria:
  - New user completing login is redirected to `/onboarding` before accessing `/app/*`.
  - Returning user with completed onboarding never sees onboarding again unless explicitly reset.
  - Interrupted onboarding session resumes at last completed step.
- Test strategy:
  - Unit: onboarding state machine and step validation.
  - Integration: user bootstrap idempotency and status persistence.
  - E2E: new-user login -> onboarding -> app landing; resume-after-refresh case.

### MVP-008 Route protection and auth-state redirect matrix
- Priority: P0
- Depends on: MVP-006, MVP-007
- Scope:
  - Implement centralized route policy for all frontend routes by auth/onboarding state.
  - Enforce consistent redirect behavior for:
    - `unauthenticated`
    - `authenticated_onboarding_incomplete`
    - `authenticated_active`
  - Prevent unauthorized route content from flashing before guard resolution.
- Implementation:
  - Add typed route meta contract (`public`, `public-only`, `auth-required`, `onboarding-only`).
  - Implement global navigation guard with startup auth hydration gate (`authReady`).
  - Define explicit redirect matrix:
    - unauthenticated + auth-required -> `/login?next=...`
    - authenticated_active + public-only (`/login`) -> `/app`
    - authenticated_onboarding_incomplete + auth-required non-onboarding -> `/onboarding`
    - authenticated_active + onboarding-only -> `/app`
  - Add loop detection/assertion logging for redirect cycles.
- Acceptance criteria:
  - No redirect loops across refreshes or direct URL entry.
  - Protected pages never render data/UI prior to auth+onboarding checks.
  - Redirect behavior is deterministic for every route class.
- Test strategy:
  - Unit: route-state matrix test suite.
  - Integration: guard behavior on app boot with delayed auth session resolution.
  - E2E: hard refresh on protected route in each auth state and verify destination.

### MVP-003 Bot identity linking by workspace/channel/user
- Priority: P0
- Depends on: MVP-001
- Scope:
  - Remove use of global `DEFAULT_USER_ID` in Telegram and bot integrations.
  - Add explicit account-linking flow mapping external identity to internal user.
  - Require signed internal calls from bots and user-level authorization mapping.
- Implementation:
  - Introduce `external_identities` table:
    - `provider`, `external_user_id`, `external_workspace_id`, `user_id`.
  - Link flow from web UI and bot connect commands.
  - Enforce linkage existence before bot-triggered actions.
- Acceptance criteria:
  - Slack/Discord/Telegram actions run under the linked account only.
  - Unlinked external identities cannot trigger privileged actions.
- Test strategy:
  - Integration tests for each provider link/unlink flow.
  - Authorization tests for linked vs unlinked channels.
  - Regression tests for existing alert command flows.

### MVP-004 Account lifecycle APIs (sessions, logout-all, delete account)
- Priority: P0
- Depends on: MVP-001, MVP-002
- Scope:
  - Back settings account UI with real APIs.
  - Add session listing and revoke-all.
  - Add account deletion with data cleanup workflow.
- Implementation:
  - Endpoints: list sessions, revoke sessions, delete account.
  - Soft-delete first; async hard-delete queue for heavy records.
- Acceptance criteria:
  - Settings page no longer shows "coming soon" for these actions.
- Test strategy:
  - Unit: lifecycle handlers.
  - Integration: data cleanup integrity and idempotency.

### MVP-005 Encrypt third-party tokens at rest
- Priority: P0
- Depends on: MVP-001
- Scope:
  - Encrypt Slack/Discord/other stored secrets in database.
  - Key rotation support.
- Implementation:
  - Envelope encryption with KMS or managed secret service.
  - Migrate existing plaintext values.
- Acceptance criteria:
  - No plaintext OAuth tokens/webhooks persisted.
- Test strategy:
  - Unit: encrypt/decrypt and rotation fallback.
  - Migration test: legacy row read/write compatibility.

## Finalization decisions

### Locked pricing, plans, and entitlements

Source of truth: `/Users/tanyaradzwamasvita/source/mintmine/backend-worker/app/services/billing/catalog.py`

- `builder`
  - Price: `$39/mo`
  - Sources: `reddit`, `hackernews`, `producthunt`
  - Search modes: `keyword`, `conversation`
  - Search quota: `1000` search units per billing period
  - Alert quota: `5` active alerts
  - Alert execution quota: `150` alert runs per billing period
  - Search depth cap: `limit_per_source <= 100`
  - History retention: `30 days`
  - Delivery channels: email, Telegram, Slack, Discord
  - Feature flags: `realtime_alerts=false`, `review_mining=false`, `deep_search=false`, `advanced_sources=false`
- `pro`
  - Price: `$79/mo`
  - Sources: `reddit`, `hackernews`, `producthunt`
  - Search modes: `keyword`, `conversation`
  - Search quota: `10000` search units per billing period
  - Alert quota: `50` active alerts
  - Alert execution quota: `1500` alert runs per billing period
  - Search depth cap: `limit_per_source <= 100`
  - History retention: `90 days`
  - Delivery channels: email, Telegram, Slack, Discord
  - Feature flags: `realtime_alerts=true`, `review_mining=true`, `deep_search=true`, `advanced_sources=false`
- Usage meter rules
  - `POST /api/search` counts as `1` search unit
  - `GET /api/reviews` counts as `1` search unit per page request
  - `GET /api/apps/search` does not count toward quota
  - Each scheduled or manual alert execution counts as `1` alert run
- Billing gate rules
  - After login + onboarding, users with no active subscription can access only billing/account surfaces
  - Blocked surfaces while unsubscribed: `/app/*`, `/settings/general`, `/settings/connectors`
  - Allowed surfaces while unsubscribed: `/settings/billing`, `/settings/account`, `/login`, `/auth/callback`, `/onboarding`

### Public API, interface, and type changes

- Extend `GET /api/auth/me` to include:
  - `plan_slug`
  - `subscription_status`
  - `billing_gate_required`
- Add billing endpoints:
  - `GET /api/billing/summary`
  - `GET /api/billing/invoices`
  - `POST /api/billing/checkout`
  - `POST /api/billing/portal`
  - `POST /api/webhooks/lemonsqueezy`
- Add usage endpoint:
  - `GET /api/usage`
- Add shared backend types:
  - `PlanSlug = builder | pro`
  - `SubscriptionStatus = none | active | past_due | cancelled | expired`
  - `UsageMetricKey = search_requests | alert_runs | active_alerts`
  - `RoutePolicy = direct | proxy_preferred | proxy_required`
- Add shared frontend contract types for:
  - billing summary
  - invoices
  - usage counters
  - entitlement flags
  - billing gate state

## EPIC B: Billing + Entitlements (Lemon Squeezy)

### MVP-101 Canonical plan catalog and billing schema
- Priority: P0
- Depends on: auth foundation already in repo
- Scope:
  - Add a code-first plan catalog with `builder` and `pro` as the only billable plans.
  - Add DB tables for `billing_customers`, `subscriptions`, `billing_events`, `billing_invoices`, `usage_counters`, and `feature_overrides`.
  - Keep the plan catalog canonical in backend code; DB stores active subscription state and overrides, not product-truth pricing definitions.
- Implementation:
  - Use the existing idempotent migration pattern in `/Users/tanyaradzwamasvita/source/mintmine/backend-worker/app/database.py`.
  - Store Lemon Squeezy product and variant IDs in env/config, mapped to plan slugs.
  - Extend `/api/auth/me` so the frontend gets billing-gate state during auth bootstrap.
- Acceptance criteria:
  - One authenticated user resolves to exactly one subscription state.
  - Plan resolution is deterministic and does not depend on frontend logic.
  - Billing-gate state is available at app boot with no extra route-guard guesswork.
- Test strategy:
  - Unit: plan resolution, override precedence, expired subscription state.
  - Integration: schema creation, unique constraints, migration idempotency.

### MVP-102 Lemon Squeezy checkout and customer portal
- Priority: P0
- Depends on: MVP-101
- Scope:
  - Replace mock plan upgrade actions with real hosted checkout and real customer portal links.
  - Require authenticated user context before checkout creation.
- Implementation:
  - Add `POST /api/billing/checkout` accepting `plan_slug`, `success_path`, `cancel_path`.
  - Add `POST /api/billing/portal` returning a provider portal URL.
  - Use landing/pricing CTAs to send logged-out users through Google login, then back to billing checkout.
- Acceptance criteria:
  - Logged-in user can start Builder or Pro checkout from billing UI and landing page pricing cards.
  - Existing customer can open Lemon Squeezy portal from settings.
  - Invalid or unavailable plan slug is rejected server-side.
- Test strategy:
  - Contract tests for checkout request/response mapping.
  - Integration tests for provider error handling and auth requirements.

### MVP-103 Lemon Squeezy webhook ingestion and subscription sync
- Priority: P0
- Depends on: MVP-101, MVP-102
- Scope:
  - Implement signed webhook processing for subscription lifecycle and invoice events.
  - Make webhook handling idempotent and replay-safe.
- Implementation:
  - Add `POST /api/webhooks/lemonsqueezy`.
  - Verify signature, persist raw event, ignore duplicates, and update subscription/invoice state.
  - Handle at minimum: created, updated, cancelled, expired, payment-success, payment-failed.
- Acceptance criteria:
  - Duplicate deliveries do not double-apply state.
  - Subscription status transitions update user entitlements within the same processing pass.
  - Invoices shown in UI come from webhook-backed data, not provider calls at render time.
- Test strategy:
  - Signed vs tampered payload tests.
  - Duplicate and out-of-order event replay tests.
  - End-to-end checkout -> webhook -> active subscription state.

### MVP-104 Entitlement engine, feature flags, and billing gate enforcement
- Priority: P0
- Depends on: MVP-101, MVP-103
- Scope:
  - Centralize entitlement checks for plan limits, feature flags, and unpaid-account gating.
  - Remove all billing/plan decisions from frontend business logic.
- Implementation:
  - Add a backend entitlement service used by search, alerts, reviews, and auth bootstrap.
  - Enforce:
    - unpaid billing gate
    - source access by plan
    - search mode access by plan
    - realtime alert access by plan
    - search depth cap by plan
    - active alert cap
  - Add override support for internal/test users.
- Acceptance criteria:
  - Unpaid users cannot reach search, alerts, inbox, or engagement.
  - Builder users cannot access `review_mining` or realtime alerts.
  - Pro users get deep search and review mining once those UIs are enabled.
- Test strategy:
  - Unit: plan matrix and override precedence.
  - Integration: route and endpoint enforcement matrix by plan and subscription state.
  - E2E: unpaid -> billing redirect, Builder -> blocked Pro feature, Pro -> access granted.

### MVP-105 Usage metering and billing-period reset jobs
- Priority: P0
- Depends on: MVP-104
- Scope:
  - Persist usage counters and reset them on billing-period boundaries.
  - Enforce quota exhaustion with clean API responses and upgrade guidance.
- Implementation:
  - Increment counters on `/api/search`, `/api/reviews`, and alert execution paths.
  - Tie counter windows to subscription current period start/end.
  - Return machine-readable quota errors with current usage and required plan.
- Acceptance criteria:
  - Search and alert usage increments exactly once per successful metered action.
  - Quotas reset when the billing period changes.
  - Exhausted quotas fail deterministically and point users to upgrade.
- Test strategy:
  - Unit: counter increments, period rollover, retry safety.
  - Integration: exhausted quota for Builder, reset on next period.
  - Regression: idempotency around retries and webhook period updates.

### MVP-106 Real billing and usage UI in settings
- Priority: P0
- Depends on: MVP-102, MVP-103, MVP-105
- Scope:
  - Replace `/Users/tanyaradzwamasvita/source/mintmine/frontend/src/services/settings.ts` mock billing data with live backend data.
  - Add usage UI showing current usage vs limits and upgrade paths.
- Implementation:
  - Update billing store/types and `/settings/billing`.
  - Show current plan, subscription status, renewal date, invoices, and usage meters.
  - Add plan comparison state for Builder vs Pro with direct checkout actions.
  - Remove all “MVP preview data” copy.
- Acceptance criteria:
  - Billing settings reflect live subscription and invoice data only.
  - Usage section shows search usage, alert runs, and active alert count against plan limits.
  - Unsubscribed user sees billing paywall state, not mock invoices.
- Test strategy:
  - Component tests for unpaid, active Builder, active Pro, past-due.
  - E2E checkout success, portal open, usage limit exhausted state.

## EPIC D: Reverse Proxy and Rate-Limit Resilience

### MVP-401 Shared outbound egress layer for source traffic
- Priority: P0
- Depends on: none
- Scope:
  - Stop making direct source requests from scattered adapters/miners.
  - Introduce one shared egress layer for outbound HTTP and browser-based scraping.
- Implementation:
  - Add a shared source client abstraction for `httpx` and Playwright.
  - Add `RoutePolicy = direct | proxy_preferred | proxy_required`.
  - Route all Reddit, Google SERP, Chrome Web Store, Shopify, Product Hunt, Hacker News, Google Play, and App Store traffic through this layer.
- Acceptance criteria:
  - Source adapters no longer instantiate unmanaged HTTP clients for external traffic.
  - Every source has an explicit route policy and timeout budget.
- Test strategy:
  - Unit: policy selection and fallback resolution.
  - Integration: one adapter per source uses the shared egress layer.

### MVP-402 Managed proxy provider integration
- Priority: P0
- Depends on: MVP-401
- Scope:
  - Add Bright Data as the primary managed proxy integration.
  - Support both HTTP requests and Playwright browser contexts.
- Implementation:
  - Add env/config for provider host, port, username, password, zone, session strategy.
  - Configure sticky sessions where needed for pagination-heavy flows.
  - Add provider health checks and a kill switch to disable proxy routing globally.
- Acceptance criteria:
  - Proxy credentials are centrally configured and never embedded in adapter code.
  - HTTP and Playwright flows can both run through the provider.
  - Proxy can be toggled off for safe rollback.
- Test strategy:
  - Dry integration test for client construction.
  - Staging smoke test for one proxied request per proxied source.

### MVP-403 Source-specific routing, retries, and miner refactors
- Priority: P0
- Depends on: MVP-402
- Scope:
  - Apply per-source routing rules and remove source-specific rate-limit fragility.
  - Refactor Google Play and App Store miners if current libraries cannot accept proxy injection.
- Implementation:
  - Default policies:
    - `google_serp`, `reddit_json`, `chrome_web_store`, `shopify_browser`: `proxy_required`
    - `producthunt_graphql`, `hn_algolia`, `hn_firebase`: `direct` with proxy-capable abstraction available but disabled by default
    - `googleplay`, `appstore`: move to proxy-capable wrapper or swap to a proxy-aware fetch implementation
  - Add backoff, retry budgets, circuit breakers, and source-level failure reasons.
- Acceptance criteria:
  - Source retries are bounded and observable.
  - Google Play and App Store no longer depend on non-proxyable black-box library calls for critical traffic.
  - User-facing search returns partial-source failure metadata instead of collapsing the whole request.
- Test strategy:
  - Unit: retry and circuit-breaker behavior.
  - Integration: simulated 429/403 upstream responses by source.
  - Regression: partial results still return normalized response shape.

### MVP-404 Proxy observability, controls, and runbooks
- Priority: P1
- Depends on: MVP-403
- Scope:
  - Make source and proxy behavior operable before launch.
- Implementation:
  - Add structured logs for source, route policy, retry count, proxy vs direct, status code, and latency.
  - Add metrics for upstream 429s, proxy failures, fallback activations, and source success rates.
  - Add per-source kill switches and documented rollback steps.
- Acceptance criteria:
  - Team can identify whether failures come from provider, source, or application code.
  - Per-source routing can be disabled without deploy-time code edits.
- Test strategy:
  - Smoke tests for metrics/log emission.
  - Runbook drill for disabling proxy on one source.

## EPIC E: Load Testing and Launch Gate

### MVP-501 k6 performance harness and staging perf environment
- Priority: P0
- Depends on: MVP-104, MVP-403
- Scope:
  - Add a reproducible load-test harness for authenticated traffic and representative search mix.
- Implementation:
  - Add `k6` scripts for:
    - auth bootstrap and session reuse
    - dashboard read traffic
    - search traffic by source mix
    - alert CRUD/list flows
  - Use a dedicated staging/perf environment with realistic seed users and seed alerts.
- Acceptance criteria:
  - Tests run repeatably without hand-built request collections.
  - Auth tokens and scenario data are generated automatically in setup.
- Test strategy:
  - Validate script correctness at low concurrency before ramp tests.

### MVP-502 Concurrency matrix and no-rate-limit launch criteria
- Priority: P0
- Depends on: MVP-501
- Scope:
  - Run staged load tests at `50`, `100`, `150`, and `200` concurrent users.
  - Measure both platform stability and upstream rate-limit resilience.
- Implementation:
  - Test mix:
    - `60%` search requests
    - `20%` alerts list/detail
    - `10%` inbox/engagement reads
    - `10%` auth/billing summary reads
  - Launch gates:
    - no user-visible backend `429` responses
    - `<1%` total request error rate
    - search p95 under `10s` at `100` users and under `15s` at `200` users
    - non-search API p95 under `750ms`
    - upstream source failures degrade to partial results, not system-wide failures
- Acceptance criteria:
  - All four concurrency stages pass with recorded evidence.
  - Rate-limit resilience is proven by logs and metrics, not assumed.
- Test strategy:
  - Produce saved reports per stage with source-level failure breakdowns.

### MVP-503 Bottleneck remediation and launch signoff
- Priority: P0
- Depends on: MVP-502
- Scope:
  - Fix the top bottlenecks uncovered by performance testing and formalize the launch signoff.
- Implementation:
  - Triage bottlenecks into app, DB, queue, and source/proxy layers.
  - Tune DB pool sizing, worker concurrency, timeouts, and retry budgets only after measured failures.
  - Record final known-safe concurrency settings in runbooks and env defaults.
- Acceptance criteria:
  - Final launch report names the safe concurrency envelope and required infra settings.
  - No unresolved `P0` perf bottlenecks remain open for launch.
- Test strategy:
  - Re-run the failed scenarios after every fix until the gate passes.

## EPIC F: Landing Page Finalization

### MVP-601 Real screenshot capture pipeline and seed states
- Priority: P0
- Depends on: current authenticated app surfaces
- Scope:
  - Replace fake dashboard/demo visuals with real product screenshots.
- Implementation:
  - Define canonical capture states for:
    - Search results
    - Alerts list/detail
    - Inbox
    - Engagement
  - Seed consistent demo data in staging or local fixture mode.
  - Capture screenshots with Playwright and export optimized assets into the frontend.
- Acceptance criteria:
  - Every landing-page screenshot is captured from the real app, not custom illustration markup.
  - Screenshots are deterministic and can be regenerated.
- Test strategy:
  - Visual review checklist across desktop and mobile crop variants.

### MVP-602 Landing page content and design audit against actual MVP
- Priority: P0
- Depends on: MVP-601
- Scope:
  - Remove inaccurate claims and align marketing copy with the real product.
- Implementation:
  - Replace waitlist-first hero with direct signup/login CTA.
  - Remove unsupported or misleading claims:
    - GitHub input/output if not live
    - YouTube references
    - WhatsApp integration
    - “50K+ posts/day” style unverified metrics
  - Update data-source, integrations, and feature sections to reflect the current app.
- Acceptance criteria:
  - Landing copy matches actual MVP features and enabled sources.
  - Hero, integrations, and pricing sections no longer contain stale or inaccurate product claims.
- Test strategy:
  - Manual content audit against the live app and enabled feature flags.

### MVP-603 Pricing, auth CTA, and billing flow alignment on landing
- Priority: P0
- Depends on: MVP-102, MVP-106, MVP-602
- Scope:
  - Align landing pricing cards, auth flow, and checkout flow into one conversion path.
- Implementation:
  - Replace the current three-tier pricing with Builder/Pro only.
  - Remove annual toggle.
  - Use direct signup CTA to `/login`.
  - Pricing card CTA behavior:
    - logged out -> `/login?next=/settings/billing?checkout=<plan_slug>`
    - logged in + unsubscribed -> billing checkout state
    - logged in + subscribed -> manage billing
  - Add analytics events for signup CTA, pricing CTA, checkout start, and checkout success return.
- Acceptance criteria:
  - Landing pricing matches the backend plan catalog exactly.
  - There is no waitlist-only dead end in the primary conversion path.
  - Logged-in and logged-out pricing CTA paths both resolve correctly.
- Test strategy:
  - E2E for logged-out pricing click, login, onboarding, billing checkout.
  - E2E for subscribed user opening portal from pricing/billing surfaces.

---

## Implementation order

1. MVP-101 -> MVP-102 -> MVP-103 -> MVP-104 -> MVP-105 -> MVP-106
2. MVP-401 -> MVP-402 -> MVP-403 -> MVP-404
3. MVP-501 -> MVP-502 -> MVP-503
4. MVP-601 -> MVP-602 -> MVP-603

## Cross-cutting test plan

### 1) Backend tests
- Billing schema and webhook replay tests.
- Entitlement and quota matrix tests.
- Search, alerts, reviews, and auth bootstrap enforcement tests by plan and subscription state.
- Reverse-proxy and upstream failure handling tests.

### 2) Frontend tests
- Billing gate route-guard tests.
- Billing settings and usage UI tests.
- Landing CTA and pricing card flow tests.

### 3) End-to-end tests
- Google login -> onboarding -> billing gate -> checkout -> webhook -> full app access.
- Builder blocked from Pro-only features.
- Pro allowed into deep search and review-mining paths.
- Unsubscribed user redirected away from blocked app routes.

### 4) Performance tests
- Saved reports for 50/100/150/200 concurrency stages.
- Source-level 429/failure analysis.
- Re-run failed scenarios after every remediation pass until launch gates pass.

## Assumptions and defaults

- Existing unrelated working-tree changes are preserved; this document update must stay isolated.
- The repo continues using the current idempotent SQLAlchemy startup-migration style in `/Users/tanyaradzwamasvita/source/mintmine/backend-worker/app/database.py`.
- Billing is authoritative in the backend; the frontend only renders provider-backed state.
- Review mining remains behind a rollout flag until the UI is intentionally exposed.
- Landing screenshots come from the real Vue app with seeded data, not design mockups.
