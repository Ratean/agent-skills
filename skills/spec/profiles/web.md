# Web Application Profile

Use for browser applications and web frontend features, together with the shared references in `spec-shell`. Formerly the separate `web-spec` skill. `ticket-spec` uses the analysis, grill, test-case, and artifact sections of this profile too; the remaining sections apply only to `spec`.

# When the Full Workflow Applies

New features and substantial changes to flows, routes, public APIs, state/data ownership, persistence, auth, cache, rendering, deployment, accessibility, or responsive contracts require the full workflow with the requirements and test-case grill.

When web is the only selected profile, a narrow fix that preserves established contracts may use the repository's normal plan-and-review workflow without a feature workspace. Switch to this workflow as soon as the scope expands.

# Repository Analysis

Inspect only relevant:

- framework, package manager, build tooling, TypeScript configuration, and deployment setup;
- routes, layouts, pages, components, forms, navigation, and design-system primitives;
- client/server rendering boundaries, browser APIs, middleware, caching, and data fetching;
- state ownership, persistence, serialization, uploads/downloads, authentication, and authorization;
- responsive behavior, accessibility, keyboard/focus, localization, and reduced motion;
- API clients, analytics, third parties, feature flags, observability, and runtime configuration;
- related contract repositories;
- unit, component, integration, browser, accessibility, visual, and runtime verification prior art.

Build an impact map across user flows, routes, responsive/accessibility contracts, state and data ownership, APIs, browser/runtime behavior, rendering, caching, security/privacy, compatibility, deployment, rollout, and verification surfaces.

# Grill Additions

Cover these branches when applicable:

- affected users, routes, navigation, reload, deep links, and unsaved-state behavior;
- loading, empty, error, success, disabled, permission, and recovery states;
- desktop/mobile/tablet behavior at meaningful breakpoints, not device brands;
- keyboard, focus, screen reader, zoom, text scaling, reduced motion, and localization;
- client/server ownership, rendering mode, hydration, cache, offline/persistence, and stale data;
- authentication, authorization, sensitive data, uploads/downloads, analytics, and third parties;
- supported browsers, deployment/runtime constraints, feature flags, rollout, and rollback.

Record browser, viewport, and runtime coverage for every applicable `TC-*`.

# Test-Case Additions

Consider relevant:

- main and alternate flows plus loading, empty, error, success, and disabled states;
- route transitions, back/forward, reload, deep links, and unsaved state;
- form boundaries, validation, authorization, API failures, retry, and recovery;
- responsive layouts, keyboard/focus order, screen reader behavior, reduced motion, zoom, and text scaling;
- supported browser/runtime differences, SSR/CSR/hydration, cache invalidation, stale data, and persistence;
- upload/download limits, security/privacy behavior, analytics contracts, and regression paths.

Case types: flow, navigation, boundary, failure, accessibility, runtime, security, regression.

# Artifact Additions

- **Experience**: end-to-end flow and state transitions; loading, empty, error, success, disabled, permission, and recovery states; behavior per meaningful breakpoint; keyboard, focus, screen reader, reduced motion, zoom, and text scaling; navigation, back, reload, deep links, and unsaved state.
- **Contracts**: API and browser-facing routes, including upload/download contracts (`API-*`: owner and callers; request, response, headers, files, and limits; auth; validation and errors; retry, idempotency, and cancellation; compatibility and rollout); browser, analytics, and integration events (`EVT-*`); third-party and browser-platform integrations (`INT-*`); public runtime configuration such as environment variables, public config, and feature flags, with client/server exposure (`CFG-*`).
- **Data**: domain, DTO, form, and serialized models (`DM-*`); persistent browser or server-backed data (`DB-*`); client state, cache, and optimistic state machines with cache keys, invalidation, persistence, and conflict behavior (`STATE-*`); URL state.
- **Runtime** tab, included when rendering, routing, browser support, cache, auth/session, SEO, hydration, deployment, or environment behavior changes: route ownership and URL state linked to `API-*`; CSR, SSR, SSG, streaming, hydration, and server/client boundaries; auth/session lifetime and cross-tab behavior; cache and offline behavior linked to `STATE-*`; supported browsers and feature fallbacks; SEO and metadata; performance budgets, bundle and network impact, environments, flags, deployment, and rollback, with every public runtime contract defined as a `CFG-*` entry.

Prefer a route, user flow, component boundary, state/data boundary, browser interaction, API contract, or runtime/deployment boundary as the verification seam. Record browser, viewport, accessibility, and rendering coverage explicitly.

# Design

New or substantially changed UI goes through `web-product-design` when installed, otherwise the repository's own design conventions, and the [design step](../references/workspace.md#design-and-visual-evidence). Its approved design is a readiness prerequisite; do not invent visual behavior in a specification.

# Planning

- The default tracer bullet delivers one narrow observable behavior through all required contract, data/state, route, UI, accessibility, and runtime surfaces. Crossing those layers does not by itself justify another step.
- `Expand` introduces a compatible route, contract, state, schema, cache, or runtime form before consumers move; `Migrate` moves consumers, data, traffic, or runtime behavior in bounded slices; `Integration verification` is for distinct browser, deployment, third-party, or cross-runtime evidence.
- Promote a substep to a step also for distinct security, runtime, or deployment risk, evidence, or review ownership.
- Do not plan mechanical top-level steps such as "create type", "add hook", or "write mapper". Keep tests with the behavior they protect unless test infrastructure is a distinct prerequisite.
- Step prerequisites often include `DESIGN_APPROVED`, an API, credentials, a feature flag, an environment, a third party, or an external migration.

Choose validation evidence by risk:

- pure logic: deterministic unit tests;
- component behavior: component tests with user-observable assertions;
- data flow: integration tests with request, error, and cache behavior;
- routes, forms, canvas, drag and drop: real browser automation;
- visual changes: screenshots at meaningful responsive states, not every arbitrary width;
- accessibility: keyboard and focus checks, automated checks, and targeted screen-reader semantics inspection;
- runtime changes: build, bundle, hydration and console, network, environment, and deployment checks.

# Execution

- Apply `web-development` to production code and the focused tests the approved change requires, and `web-test` to a separately approved test-only phase, when installed; otherwise follow the repository's own conventions.
- Run the step's exact automated and browser validation. For UI changes capture the approved responsive screenshot matrix and include current evidence in the review.
- Apply `web-code-review` when installed, otherwise the repository's own review conventions, as local self-review of the full step diff, approved behavior, code, runtime, accessibility, visual evidence, and step DoD. For UI changes this review issues `VISUAL_ACCEPTED` or another visual verdict from the `web-product-design` visual acceptance workflow.
