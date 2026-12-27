---
name: mobile-code-review
description: Review Kotlin Multiplatform and Compose Multiplatform mobile changes for Android and iOS. Use for pull requests, diffs, and mandatory self-review covering correctness, source-set purity, state and lifecycle, coroutines and Flow, Compose behavior, navigation, accessibility, platform parity, persistence, integrations, performance, tests, and specification Definition of Done. For Java or Kotlin backend services use `code-review`.
metadata:
  version: "1.3"
---

# Scope

Review KMP and Compose mobile changes. Remain read-only.

- Write findings in the user's language; review documents written for people follow the configured [`languages`](../spec-shell/configuration.md) (default English).
- Keep code identifiers and technical names in English.
- Do not edit, format, generate, stage, commit, or run validation that writes build/cache artifacts. Request missing validation from the owning implementation workflow.

# Execution Mode

- Perform mobile review directly in the current session.
- Load and apply `../kotlin-multiplatform-development/SKILL.md` when production code is in scope.
- Load and apply `../kotlin-multiplatform-test/SKILL.md` when tests are in scope.
- Review the `SPEC_APPROVED` step, complete step diff, affected spec/design artifacts, exact validation results, Android/iOS evidence, previous findings and their resolution evidence, and applicable project rules.
- Label mandatory post-implementation review as a self-review. Apply confirmed fixes once through `kotlin-multiplatform-development` or `kotlin-multiplatform-test`, rerun focused validation there, and report remaining findings honestly.
- Do not describe self-review as independent acceptance.

# Review Method

1. Inspect the actual diff and surrounding code.
2. Identify affected modules, source sets, platforms, screens, states, contracts, and tests.
3. Distinguish regressions introduced by the change from pre-existing behavior.
4. Verify the approved scope and spec Definition of Done when present.
5. Evaluate every Definition of Done row as `Passed`, `Failed`, or `Not verified` and cite concrete evidence.
6. Verify that implementation discoveries and accepted behavior are synchronized into the relevant sections of the feature or change `spec.html`.
7. For UI-changing work, verify that the referenced design has `DESIGN_APPROVED` in the spec's Experience tab, then issue the step's visual verdict against current screenshots (see Design and Visual Evidence).
8. Report only actionable, evidence-backed findings with file and line references when available.
9. Lead with the step verdict, then findings ordered from `[P0]` to `[P3]`.
10. If no findings exist, say so and list only meaningful residual risks or unverified platforms.

# Mandatory Checks

## Correctness and Contracts

- Verify user-visible behavior, edge cases, error recovery, navigation results, and compatibility.
- Check UI, navigation, public Kotlin, platform, external, persistence, and serialization contracts affected by the diff.
- Flag invented states, routes, fields, dependencies, platform behavior, or error semantics not approved by the spec.
- Check that typed boundaries are preserved and platform/transport errors do not leak into domain APIs unintentionally.

## Source Sets and Architecture

- Flag Android, Apple, JVM-only, or native-only APIs leaking into the wrong shared source set.
- Flag platform objects exposed through common contracts.
- Verify that `expect`/`actual` is necessary, minimal, and behaviorally equivalent where parity is required.
- Flag duplicated business rules across platform implementations.
- Check domain independence from Compose and platform frameworks.
- Check for unclear mapping between remote, persisted, domain, and UI models.
- Check explicit dead code and reuse opportunities in every review.

## State, Lifecycle, and Concurrency

- Verify immutable state, state transitions, one-off effect handling, and state ownership.
- Flag durable events modeled in a way that repeats navigation, messages, permission prompts, or other effects.
- Check structured concurrency, cancellation propagation, dispatcher correctness, scope ownership, and cleanup.
- Flag `GlobalScope`, unmanaged scopes, swallowed `CancellationException`, blocking UI-thread work, duplicate collectors, and repeated upstream operations.
- Check recreation, navigation, background/foreground, and process-restoration behavior when relevant.
- Check retained Activity, Context, ViewController, callbacks, observers, streams, handles, and native resources.

## Compose UI, Navigation, and Accessibility

- Flag business logic, blocking work, dependency lookup, or uncontrolled mutation inside composables.
- Check side effects, recomposition triggers, state hoisting, stable list keys, and expensive work during composition.
- Verify loading, empty, error, retry, disabled, cancellation, and permission-denied states required by the contract.
- Check route arguments, results, back behavior, deep links, and duplicate navigation.
- For every added or changed screen, route, or entry point, search the whole app, not only the diff, for other implementations of the same destination. List the entry points checked and the route each one opens.
- Flag a second screen, route, or state-holder type for an existing destination as `FIX_REQUIRED`, even when it looks and works correctly. Accept it only when the approved spec records a different user purpose. Report duplicates that predate the change separately, as pre-existing.
- Check semantics, labels, roles, focus, touch targets, keyboard/insets, safe areas, localization, and supported screen sizes.

## Platform Parity

- Review Android and iOS implementations separately.
- Flag silent behavioral drift between platforms when parity is required.
- Verify intentional differences are documented and tested.
- Check permission, file, sharing, deep-link, lifecycle, and native interop outcomes for both platforms when affected.
- Do not treat a successful shared compile as proof that both platforms work.

## Data, Security, and Performance

- Check offline, cache, retry, timeout, migration, serialization, and schema compatibility behavior.
- Flag sensitive financial, personal, token, or file content in logs or diagnostics.
- Check duplicate network/storage calls, unbounded streams or collections, leaks, unnecessary recomposition, and expensive main-thread work.
- Flag dependency or deployment-target changes that are absent from the `SPEC_APPROVED` step or exceed its confirmed impact.

## Tests and Validation

- Verify coverage for new behavior, regressions, state transitions, cancellation, failures, platform adapters, and UI semantics.
- Flag tests that assert implementation details, rely on sleeps or wall time, or claim cross-platform behavior from only one target.
- Verify exact reported Gradle tasks and platform validation against the affected surface. Treat a passed UI flow as stale when a later fix changed its screens or the shared code it uses.
- Check every spec Definition of Done item against code, tests, and concrete validation evidence.

## Design and Visual Evidence

- For normal UI-changing steps, verify `DESIGN_APPROVED` and review the current screenshot manifest and Android/iOS visual evidence directly. This review issues the visual verdict: apply the `product-design` review checklist and record one of its visual verdicts (`VISUAL_ACCEPTED`, `VISUAL_FIX_REQUIRED`, `SCREENSHOT_REQUIRED`, `DESIGN_SYNC_REQUIRED`, or `USER_DECISION_REQUIRED`) in the step DoD before the step verdict. A separate visual reviewer is not required.
- Ensure screenshot evidence comes from the reviewed build, or from an earlier one with no later change affecting that screen, state, or configuration, and matches the state, platform, theme, font scale, locale, and device/size required by the approved matrix.
- Do not require pixel-identical Android/iOS output; verify approved shared intent and explicit platform differences.
- Missing or stale required visual evidence blocks `STEP_ACCEPTED` and normally requires `VALIDATION_REQUIRED` unless code/design defects require a stronger verdict.

# Step Acceptance Verdict

Return exactly one primary verdict:

- `STEP_ACCEPTED`: no in-scope finding remains, every Definition of Done row is `Passed`, required spec/design synchronization is complete, UI-changing work has current `VISUAL_ACCEPTED`, and validation covers every affected required platform;
- `FIX_REQUIRED`: production code or tests contain an actionable defect, regression, architecture violation, missing coverage, or incomplete implementation;
- `VALIDATION_REQUIRED`: code and tests have no proven defect, but mandatory build, test, device, simulator, or platform evidence is missing or stale;
- `SPEC_SYNC_REQUIRED`: implementation is within confirmed scope but the step or a tab of `spec.html` (Contracts, Data, Platforms, Experience) does not match implemented reality;
- `USER_DECISION_REQUIRED`: acceptance or correction requires changing or resolving product behavior, scope, supported platforms, sensitive-data handling, public/backend contracts, paid/restrictive dependencies, irreversible migration, or destructive action.

When multiple blockers exist, choose the highest-impact primary verdict and list every blocker. Never return `STEP_ACCEPTED` with a failed or unverified Definition of Done item, unresolved finding, missing required platform evidence, or stale spec.

# Output Contract

Use this exact section order. Write `not found` when a findings section has no finding.

1. `Step Verdict`
2. `Main Findings`
3. `Source Sets and Architecture`
4. `State, Lifecycle, and Concurrency`
5. `Compose UI, Navigation, and Accessibility`
6. `Platform Parity`
7. `Unused Code and Reuse`
8. `Tests and Validation`
9. `Definition of Done Evidence`
10. `Design and Visual Evidence`
11. `Performance, Data, and Security`
12. `Residual Risks`

In `Definition of Done Evidence`, include one table row per step DoD item with result and evidence. For each finding state the repository-relative file and line, problem, concrete impact or scenario, evidence, and required correction. Order findings by severity and avoid changelog-style summaries.
