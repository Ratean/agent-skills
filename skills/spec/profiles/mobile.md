# Mobile Profile (Kotlin Multiplatform)

Use for Kotlin Multiplatform and Compose Multiplatform features targeting Android and iOS, together with the shared references in `spec-shell`. Formerly the separate `mobile-spec` skill. For another mobile stack, apply the platform-neutral parts with the repository's own equivalents of source sets and platform adapters. `ticket-spec` uses the analysis, grill, test-case, and artifact sections of this profile too; the remaining sections apply only to `spec`.

Treat Android and iOS as separate validation surfaces.

# Repository Analysis

Inspect only relevant:

- Gradle modules, plugins, version catalogs, source sets, targets, and build variants;
- `commonMain`, `androidMain`, `iosMain`, and intermediate source sets;
- shared domain, data, presentation, navigation, and Compose UI code;
- screen state, events, effects, lifecycle, coroutine scopes, and cancellation;
- Android/iOS hosts, adapters, resources, permissions, and platform APIs;
- networking, serialization, persistence, files, deep links, notifications, and external SDKs;
- repository-owned design artifacts, tokens, components, mockups, and screenshot evidence;
- common, platform, UI, integration, screenshot, and device/simulator verification prior art.

Inspect relevant modules and source sets; do not copy large code blocks into the specification.

Build an impact map across user-visible states, navigation, shared/platform ownership, public Kotlin and `expect`/`actual` boundaries, contracts, models, lifecycle, offline/recovery behavior, parity, accessibility, compatibility, rollout, and verification surfaces. For each surface record current behavior, target behavior, owning module or source set, Android/iOS applicability, compatibility risk, and validation evidence.

Do not assume controllers, services, jobs, listeners, schedulers, queues, topics, DLQ, Spring, JPA, Lombok, server transactions, server database migrations, SQL validation, or server metrics/logging; use them only when the feature actually integrates with such a surface. Do not assume fixed navigation, DI, database, networking, resource, or test libraries. Discover them from the project and capture any proposed change as an advisory in the specification; require a user decision only for material product, scope, platform, privacy, contract, cost/licensing, migration, or destructive impact.

# Grill Additions

Cover these branches when applicable:

- supported platforms, minimum OS behavior, parity, approved differences, and fallbacks;
- screens, loading/empty/error/success states, navigation, back, reload, and deep links;
- shared versus platform ownership when it changes behavior, dependencies, cost, or compatibility;
- lifecycle, process recreation, state restoration, cancellation, and background behavior;
- permissions, files, notifications, biometrics, sensitive data, and external SDKs;
- offline/cache/synchronization, stale data, conflicts, migrations, and app-version compatibility;
- localization, accessibility, adaptive layout, observability, rollout, and rollback.

Record Android, iOS, and configuration coverage for every applicable `TC-*`.

# Test-Case Additions

Consider relevant:

- main and alternate flows plus loading, empty, error, success, and disabled states;
- navigation, back, deep links, process recreation, restoration, and cancellation;
- offline, stale/cache behavior, timeout, retry, recovery, and synchronization conflicts;
- permission granted, denied, restricted, revoked, or capability-unavailable states;
- Android/iOS parity, approved differences, minimum-OS fallbacks, and version compatibility;
- lifecycle/background transitions, accessibility, localization, adaptive layout, and sensitive-data behavior.

Case types: flow, state, boundary, failure, lifecycle, parity, accessibility, regression. An active change's before/after scenarios show Android and iOS separately when they differ.

# Artifact Additions

- **Overview**: responsibility split between shared code, Android, and iOS.
- **Experience**: user scenario; screens and components; observable UI states; actions, events, and one-time effects; navigation, back behavior, and deep links; lifecycle and state restoration; accessibility, localization, and adaptive layout; UX acceptance criteria. Include only confirmed or derived behavior; do not invent standard states to fill the list.
  - For each screen, record its canonical route, all entry points, and whether it is new or existing. Justify any new screen whose purpose overlaps an existing one.
- **Contracts**: remote APIs with session behavior, errors, timeout, cancellation, and retry (`API-*`); deep links and navigation entries with arguments, validation, fallback, and back behavior (`API-*`); notifications and analytics events with trigger, payload, privacy, and compatibility (`EVT-*`); public shared/platform boundaries and native integrations with the common contract, Android and iOS implementations, cancellation, and errors (`INT-*`); feature flags and platform configuration with platform coverage (`CFG-*`); screen inputs, states, events, and effects; public Kotlin APIs and `expect`/`actual`.
- **Data**: domain and serialization models (`DM-*`); UI state holders and state machines with source of truth, transitions, lifecycle, restoration, concurrency, and cancellation (`STATE-*`); repository and data-source boundaries (`DM-*`); local persistence, preferences, and caches with invalidation and retention (`DB-*`); offline, synchronization, and conflict states (`STATE-*`); schema migrations with from/to version, backfill, rollback, and compatibility (`DB-*`); configuration models with platform overrides, mapped to `CFG-*` or marked internal-only.
- **Platforms** tab, included for native capabilities, permissions, host configuration, or Android/iOS differences: a parity matrix (behavior, shared, Android, iOS, whether the difference is approved); source-set ownership; interface or `expect`/`actual` boundaries; permissions and denied/restricted states; lifecycle and background behavior; Android and iOS host/configuration impact; fallbacks for unavailable capabilities; the platform validation matrix.

Prefer a route, screen, navigation flow, shared use case/state holder, platform adapter, remote/serialization contract, or persistence boundary as the verification seam. Record Android/iOS/configuration coverage explicitly.

# Design

New or substantially changed UI goes through `product-design` when installed, otherwise the repository's own design conventions, and the [design step](../references/workspace.md#design-and-visual-evidence). Its approved design is a readiness prerequisite and the visual source of truth; do not invent visual behavior in a specification or a step.

# Planning

Before deriving steps, verify that critical product and architecture decisions are resolved. Choices such as local versus remote processing, persisted versus transient data, shared versus platform ownership, supported file behavior, or dependency strategy change the graph; until they are resolved, show only named workstreams and do not imply a step count, source-set placement, library, or platform API.

- The default tracer bullet is cross-platform: one narrow observable behavior through all required shared, Compose, data, and platform surfaces. Different source sets or platforms do not automatically become different steps.
- `Expand` introduces a compatible contract, state, schema, route, or platform capability; `Migrate` moves consumers, data, or platform behavior in bounded slices; `Integration verification` is for distinct host-app, backend-compatibility, device, or cross-platform evidence. Use `Expand -> Migrate -> Contract` for persistence schemas, serialization, navigation state, backend contracts, and public shared/platform APIs.
- Also split for distinct permissions/entitlements, migration safety, or compatibility handling. Steps named only "Create ViewModel", "Add Composable", "Add DTO", or "Write tests" are substeps.
- A substep names its source set or platform (`commonMain`, `androidMain`, `iosMain`) with its files. Merge purely mechanical substeps that do not form useful intermediate diffs.
- Separate Android and iOS DoD criteria when their evidence differs. Step prerequisites often include `DESIGN_APPROVED`, a backend contract, SDK or configuration, credentials, a feature flag, or an external migration.

Consider these dependencies without forcing them when the project differs:

1. Approved contract and model before their consumers.
2. Shared capability interface before platform adapters.
3. Platform adapters before shared orchestration uses them.
4. State behavior before UI rendering depends on it.
5. Navigation contract before deep-link or host integration.
6. Persistence migration before reading a new schema.
7. Test fixtures alongside the behavior they validate.
8. Android and iOS validation before claiming cross-platform completion.

# Execution

- Use `kotlin-multiplatform-development` for production code and `kotlin-multiplatform-test` for tests included in the authorized scope when installed; otherwise follow the repository's own conventions.
- For a UI-changing step, compare every affected screen with the approved design on each affected platform and fix the findings before automated UI flows; run those flows by the device-run rules of `kotlin-multiplatform-test` when installed. Then synchronize the spec and design, and complete the risk-based screenshot matrix for affected platform and configuration rows, reusing captures from the walkthrough and flows that are still current: no later change affects their screen, state, or configuration.
- Apply `mobile-code-review` when installed, otherwise the repository's own review conventions, as local self-review of the approved step, the full step diff, affected spec/design artifacts, exact validation commands and results, required visual evidence, and earlier findings with their resolution evidence. For UI changes this review issues `VISUAL_ACCEPTED` or another visual verdict from the `product-design` visual acceptance workflow.
