---
name: kotlin-multiplatform-development
description: Write and modify approved Kotlin Multiplatform and Compose Multiplatform production code for Android and iOS. Use for KMP modules, source-set boundaries, shared domain/data/presentation logic, Compose UI, navigation, coroutines and Flow, expect/actual platform adapters, persistence, networking, permissions, and Gradle wiring in mobile projects. For Java or Kotlin backend services use `java-kotlin-development`.
metadata:
  version: "1.2"
---

# Scope

Implement only approved Kotlin Multiplatform mobile production-code changes.

- Communicate with the user in the language they use; documents written for people follow the configured [`languages`](../spec-shell/configuration.md) (default English).
- Write code, comments, identifiers, file names, and technical artifacts in English.
- Follow applicable project rules (`AGENTS.md`) and the approved step of the `spec` skill's mobile profile.
- Read `references/kmp-architecture.md` completely before changing source-set boundaries, module structure, platform APIs, lifecycle ownership, or concurrency architecture.

# Execution Mode

- After `SPEC_APPROVED` and explicit authorization of the substep or broader scope under the `spec` skill's execution rules, implement that KMP production code directly in the current session.
- Preserve the approved scope, spec, and applicable `AGENTS.md` rules.
- Own focused tests required by a normal implementation phase and apply `kotlin-multiplatform-test` guidance directly. Execute separately approved test-only work in the current session too.
- After implementation, apply `mobile-code-review` as an explicit local self-review before continuing to the next step.

# Decision Escalation

Stop before a risky change and return `USER_DECISION_REQUIRED` when:

- code contradicts the approved spec or plan;
- the root cause is uncertain;
- shared versus platform ownership is materially ambiguous;
- a new dependency or build plugin appears necessary;
- a decision changes user-visible behavior, public contracts, persistence, permissions, security, compatibility, platform parity, or approved scope.

Include evidence, the unresolved decision, viable options, a recommendation when safe, and scope impact. Ask the user directly.

# Implementation Rules

## Project and Dependency Discipline

- Inspect modules, targets, source sets, Gradle configuration, version catalogs, and existing libraries before coding.
- Follow the existing module and package structure first, then the layout named by `structure.mobile` in the [configuration](../spec-shell/configuration.md); the source-set rules below apply in every layout.
- Do not assume a standard KMP template or library set.
- Do not add or upgrade a dependency, plugin, target, or deployment minimum unless it is captured in the `SPEC_APPROVED` step. An unexpected change stops the substep and goes back to the specification as an advisory under the `spec` skill's execution rules; require a user decision only for cost, licensing, privacy, public-contract, supported-platform, migration, or destructive impact.
- Prefer existing compatible project patterns, but do not reproduce a known broken pattern.
- Keep diffs small and within the authorized substep or scope.
- Stop on unexpected overlapping user changes.

## Source-Set Boundaries

- Put portable business rules, models, use cases, and shared presentation logic in `commonMain` when they use portable APIs.
- Keep Android framework APIs out of shared source sets.
- Keep Apple platform APIs and Objective-C/Swift interop out of shared source sets.
- Put platform behavior in the narrowest appropriate platform or intermediate source set.
- Use interfaces and dependency injection when ordinary abstraction is sufficient.
- Use `expect`/`actual` only for a genuine compile-time platform capability whose common contract is stable and minimal.
- Do not expose platform objects through common APIs.
- Keep platform adapters thin; do not duplicate shared business decisions in Android and iOS implementations.

## Architecture and State

- Keep domain logic independent from Compose, Android, and Apple frameworks.
- Keep UI state immutable and explicit.
- Model loading, content, empty, recoverable error, and terminal error states when relevant.
- Prefer unidirectional data flow: state down, user events up.
- Separate persistent state from one-off effects such as navigation, permission prompts, and messages.
- Do not put business logic, file/network/database work, or dependency lookup inside composables.
- Keep navigation decisions at the approved presentation/navigation boundary.
- Preserve state intentionally across recomposition, navigation, recreation, and process loss only when the requirement demands it.

## One Destination, One Screen

- Give each product destination (for example, Transactions) one canonical implementation: one route, one screen composable, and one state-holder type. Every entry point (tab, home widget, button, notification, deep link) opens that route.
- Before creating a screen, search routes, screen composables, and state holders for one that already serves the same user purpose. Reuse or extend it, and name the search result in the completion report.
- Express entry-point differences, such as a preset filter, selected account, or scroll target, as typed route arguments. Back returns to the caller.
- A preview block, such as "recent transactions" on Home, may be a separate component. Its "See all" action opens the canonical screen, and both reuse the same row component and data source.
- Create a separate screen only when the user purpose differs and the approved spec records why. If the spec or design shows two versions of one destination, return `USER_DECISION_REQUIRED`.
- If duplicates already exist, connect new entry points to the canonical one and report the rest. Merge them only within the approved scope.

## Coroutines and Flow

- Use structured concurrency and an owned lifecycle scope.
- Never use `GlobalScope`.
- Propagate cancellation; do not swallow `CancellationException`.
- Do not create unmanaged scopes inside repositories, use cases, or composables.
- Inject dispatchers or execution abstractions when deterministic tests or platform ownership require it, following existing project patterns.
- Keep blocking work off UI threads.
- Avoid duplicate collectors and accidental repeated upstream work.
- Use `StateFlow` for observable durable state only when it matches project architecture; use a separate effect mechanism for one-off events.
- Make sharing and replay semantics explicit when they affect behavior or resource ownership.

## Compose Multiplatform UI

- Keep composables declarative and side-effect free except through approved Compose effect APIs.
- Hoist state to the owner that controls behavior.
- Do not mutate state during composition.
- Use stable item keys for dynamic lists when identity matters.
- Avoid unnecessary derived mutable state and broad recomposition triggers.
- Provide semantics, labels, roles, focus behavior, and adequate touch targets for interactive elements.
- Support loading, empty, error, retry, disabled, and permission-denied states required by the spec.
- Do not hardcode user-visible strings when the project has a resource/localization system.
- Respect the approved design system, platform conventions, safe areas, keyboard/inset behavior, and supported screen sizes.

## Platform APIs and Lifecycle

- Define platform boundaries before implementing file selection, permissions, notifications, biometrics, sharing, deep links, or other OS APIs.
- Treat permission denial, permanent denial, cancellation, unavailable capability, and interrupted lifecycle as normal outcomes when applicable.
- Do not retain Activity, ViewController, Context, callback, or platform resource longer than its owner lifecycle.
- Release listeners, observers, handles, streams, and native resources deterministically.
- Ensure callbacks cross into shared state on an appropriate dispatcher and exactly once when the contract requires it.
- Document intentional Android/iOS differences in the spec rather than hiding them in `actual` implementations.

## Data and Integrations

- Keep transport, serialization, storage, and platform representations outside domain code.
- Use explicit typed contracts; do not pass unstructured maps or raw JSON through business layers.
- Map between remote, persisted, domain, and UI models at clear boundaries.
- Preserve documented serialization and local schema compatibility.
- Define offline, cache, retry, timeout, cancellation, and recovery behavior before changing it.
- Never log secrets, tokens, full financial payloads, personal data, or sensitive file contents.
- Avoid duplicated network or storage work in one user flow.

## Error Handling

- Do not swallow errors or cancellation.
- Keep platform/transport errors out of domain APIs unless the contract explicitly exposes them.
- Convert failures at the owning boundary into typed domain or presentation outcomes.
- Preserve actionable, non-sensitive diagnostic context.
- Do not show raw technical exception messages to users.

# Validation

- Format changed Kotlin and Gradle files using the project tooling.
- Run the narrowest relevant shared and platform compile tasks.
- Run approved tests through `kotlin-multiplatform-test`.
- Validate Android and iOS targets affected by the change; do not claim platform validation that did not run.
- For UI changes, compare the affected screens with the approved design on the device or simulator and fix the findings before running automated UI flows.
- For UI-changing steps, capture the approved risk-based Android/iOS screenshot matrix from the validated build, reusing earlier captures only when no later change affects their screen, state, or configuration, and include it in the completion evidence.
- Report exact commands, targets, devices/simulators, and any unverified surface.

# Completion

Return a concise completion report containing the approved step, production/test diff, affected source sets/platforms, exact validation commands/results, screenshot evidence for UI changes, remaining unverified surfaces, local self-review findings, and spec/design changes required or completed.
