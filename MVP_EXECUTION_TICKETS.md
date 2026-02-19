# MintMine MVP Execution Tickets

Last updated: 2026-02-14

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
   - Successful paid subscription flow.
   - Webhook updates access state.
   - Feature limits enforced by plan.

### Phase 3 (P1): Analytics hardening
1. MVP-201 -> MVP-202 -> MVP-203
2. Exit criteria:
   - Trusted KPI set.
   - Event quality checks and anti-noise guards.

### Phase 4 (P1): Quality, CI, and release readiness
1. MVP-301 -> MVP-302 -> MVP-303 -> MVP-304
2. Exit criteria:
   - Green CI gate (unit + integration + e2e).
   - Runbooks + monitoring + rollback strategy in place.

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

## EPIC B: Billing + Entitlements (Lemon Squeezy)

### MVP-101 Billing domain model and plan catalog
- Priority: P0
- Depends on: MVP-001
- Scope:
  - Create internal billing model:
    - `plans`, `subscriptions`, `entitlements`, `usage_counters`, `billing_events`.
  - Map Lemon Squeezy product/variant IDs to plans.
- Implementation:
  - Schema migrations and plan seed data.
- Acceptance criteria:
  - Single source of truth for access checks by user.
- Test strategy:
  - Unit: plan resolution and entitlement merge logic.
  - Integration: DB constraints and migration checks.

### MVP-102 Checkout/session endpoint and upgrade path
- Priority: P0
- Depends on: MVP-101
- Scope:
  - Add API endpoint to create hosted checkout link/session for selected plan.
  - Add upgrade/downgrade entry points.
- Implementation:
  - Include immutable internal user reference in checkout custom data.
  - Return URLs and cancellation behavior.
- Acceptance criteria:
  - Authenticated user can start checkout from Billing page.
- Test strategy:
  - Integration: checkout request validation and provider error handling.
  - Contract: provider API response mapping.

### MVP-103 Webhook ingestion and signature verification
- Priority: P0
- Depends on: MVP-102
- Scope:
  - Implement Lemon Squeezy webhook endpoint with signing secret verification.
  - Handle subscription lifecycle events (created/updated/cancelled/expired, payment failures).
- Implementation:
  - Idempotency table keyed by provider event id.
  - Retry-safe processing with dead-letter handling.
  - Update `subscriptions` and `entitlements`.
- Acceptance criteria:
  - Duplicate webhook deliveries do not double-apply state changes.
  - Entitlements update within SLA after webhook receipt.
- Test strategy:
  - Contract tests: signed and tampered webhook payloads.
  - Integration: replay events, out-of-order events, duplicate events.

### MVP-104 Entitlement middleware on expensive endpoints
- Priority: P0
- Depends on: MVP-103
- Scope:
  - Enforce plan limits on:
    - Search requests
    - Alert creation/count
    - Run frequency/depth/limits
    - Connector/channel quotas
- Implementation:
  - Central policy engine for request admission and quota checks.
  - Clear API error codes/messages for over-limit conditions.
- Acceptance criteria:
  - Free/Starter users cannot exceed configured limits.
- Test strategy:
  - Unit: limit evaluation.
  - Integration: per-plan behavior matrix.

### MVP-105 Billing UI wiring (real data)
- Priority: P0
- Depends on: MVP-102, MVP-103
- Scope:
  - Replace mock billing plan/invoice data with backend-backed APIs.
  - Add "Manage billing" (customer portal link).
  - Show current plan, renewal date, invoice history, payment status.
- Implementation:
  - Settings store -> live billing API.
- Acceptance criteria:
  - Billing page reflects live subscription data only.
- Test strategy:
  - Component tests with mocked API states.
  - E2E checkout -> webhook -> UI reflects new plan.

### MVP-106 Dunning and access grace policies
- Priority: P0
- Depends on: MVP-103, MVP-104
- Scope:
  - Define business rules for payment failure:
    - grace period, degraded mode, suspension.
  - User-facing notifications (inbox + email/channel).
- Implementation:
  - Policy config + scheduler checks.
- Acceptance criteria:
  - Payment failure path is deterministic and communicated.
- Test strategy:
  - Integration scenarios across lifecycle states.

## EPIC C: Analytics quality and governance

### MVP-201 Unified analytics event schema
- Priority: P1
- Depends on: MVP-001
- Scope:
  - Define event taxonomy (`ui.*`, `search.*`, `alert.*`, `billing.*`, `channel.*`).
  - Versioned schema and required fields per event.
- Implementation:
  - Shared TS/Python event contracts.
  - Validation wrappers in frontend and backend.
- Acceptance criteria:
  - No ad-hoc events outside schema in production path.
- Test strategy:
  - Unit schema validation.
  - CI check for unknown event names.

### MVP-202 Analytics sink integration (choose provider)
- Priority: P1
- Depends on: MVP-201
- Scope:
  - Implement one primary analytics sink (PostHog/Mixpanel/Amplitude).
  - Server-side mirrored event ingestion for critical events.
- Implementation:
  - Client SDK + server transport with retry/backoff.
  - PII redaction policy before send.
- Acceptance criteria:
  - Key product funnel visible and queryable.
- Test strategy:
  - Integration with staging project keys.
  - Delivery failure resilience tests.

### MVP-203 Engagement KPI dashboards and data quality checks
- Priority: P1
- Depends on: MVP-202
- Scope:
  - Define and publish MVP KPI set:
    - activation, retention, alerts created, run success rate, paid conversion.
  - Build scheduled data-quality checks (missing events, cardinality anomalies).
- Implementation:
  - Nightly audit job + alerting.
- Acceptance criteria:
  - KPI definitions documented and reproducible.
- Test strategy:
  - Data reconciliation tests against backend source-of-truth tables.

## EPIC D: Reliability, CI, and release

### MVP-301 Replace unsafe cursor handling in reviews pagination
- Priority: P0
- Depends on: none
- Scope:
  - Replace pickle-based cursor decode/encode with signed, typed, non-executable token format.
- Implementation:
  - Cursor payload as compact JSON + HMAC signature.
- Acceptance criteria:
  - No `pickle.loads` in request path.
- Test strategy:
  - Security tests for malformed cursor/token forgery.

### MVP-302 Standardized migrations and startup behavior
- Priority: P0
- Depends on: none
- Scope:
  - Move to explicit migration pipeline for backend-worker schema changes.
  - Remove implicit schema mutation on app startup.
- Implementation:
  - Alembic baseline + migration CI checks.
- Acceptance criteria:
  - Production startup does not alter schema automatically.
- Test strategy:
  - Migration up/down tests on ephemeral DB.

### MVP-303 CI quality gate and test matrix
- Priority: P0
- Depends on: MVP-001..MVP-009, MVP-101..MVP-106 core features
- Scope:
  - Add CI pipelines for:
    - frontend lint/typecheck/unit/e2e
    - backend unit/integration/smoke
    - bot integration tests
  - Add required status checks for merge.
- Implementation:
  - Introduce deterministic test fixtures and seeded environments.
- Acceptance criteria:
  - Main branch protected by green checks.
- Test strategy:
  - CI pipeline itself validated via dry-runs and flaky test quarantine policy.

### MVP-304 Observability and incident readiness
- Priority: P1
- Depends on: MVP-303
- Scope:
  - Structured logs with correlation IDs.
  - Metrics and alerting for API latency, error rates, queue backlog, webhook failures.
  - Runbooks for auth outage, billing webhook backlog, provider downtime.
- Implementation:
  - Health endpoints aligned to real dependencies.
- Acceptance criteria:
  - On-call can detect and triage top 5 incident classes in <10 min.
- Test strategy:
  - Game-day drills in staging.

---

## Cross-cutting test plan

### 1) Unit tests
- Auth validators, entitlement rules, webhook signature verification, cursor codec.
- Coverage goal: >85% for critical modules (auth, billing, entitlement, webhook processing).

### 2) Integration tests
- API + DB + queue with real Postgres/Redis test containers.
- Webhook lifecycle tests with recorded fixture payloads.
- Multi-user isolation tests across all user-scoped endpoints.

### 3) Contract tests
- Provider contracts for Lemon Squeezy webhook payload schema and retries.
- Strict versioned payload fixtures stored in repo.

### 4) E2E tests
- Critical happy path:
  - Google signup/login -> internal account provision -> onboarding -> create alert -> run alert -> receive notification.
  - subscribe -> webhook -> entitlement upgrade -> higher limits unlocked.
- Critical failure path:
  - payment failure -> dunning -> access downgrade.
  - unauthenticated deep-link -> login -> onboarding (if new user) -> intended destination.

### 5) Security tests
- JWT tampering/expiry checks.
- Webhook signature tampering and replay tests.
- Secret scanning in CI.

### 6) Performance and reliability
- Load test search endpoints and webhook ingest.
- Queue backlog and retry exhaustion scenarios.

### 7) Smoke tests (post-deploy)
- Auth login, billing status read, one webhook simulation, one alert run.

---

## Suggested sprint breakdown

### Sprint 1 (P0 foundation)
- MVP-001, MVP-002, MVP-009, MVP-006, MVP-301

### Sprint 2 (P0 auth completion + identity hardening)
- MVP-007, MVP-008, MVP-003, MVP-005, MVP-302

### Sprint 3 (P0 billing core)
- MVP-101, MVP-102, MVP-103

### Sprint 4 (P0 entitlement + release gate)
- MVP-104, MVP-105, MVP-106, MVP-004, MVP-303

### Sprint 5 (P1 analytics + operations)
- MVP-201, MVP-202, MVP-203, MVP-304

---

## Release readiness checklist

- [ ] All P0 tickets complete with passing tests.
- [ ] Billing webhooks validated in staging with replay tests.
- [ ] Google-only login path validated (no email/password exposure in MVP).
- [ ] First-time Google auth creates exactly one internal user account.
- [ ] `/login` public route behavior and redirect matrix validated.
- [ ] Onboarding gate and resume behavior validated.
- [ ] Multi-user isolation verified.
- [ ] No plaintext provider tokens in DB.
- [ ] CI required checks enforced.
- [ ] Rollback and incident runbooks validated.
