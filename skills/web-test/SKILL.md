---
name: web-test
description: Write and maintain focused automated tests for web applications. Use for TypeScript and JavaScript unit tests, React/component tests, API and state integration tests, accessibility assertions, browser end-to-end flows, visual evidence, and regression coverage tied to approved web behavior.
metadata:
  version: "1.0"
---

# Purpose

Protect approved web behavior with deterministic, user-observable tests at the cheapest reliable layer.

# Execution Mode

- Execute web test work directly in the current session.
- Keep focused tests in the same implementation phase; a separately approved test-only phase is also executed directly.
- Do not change production behavior to make a weak test pass. Report a production defect to the user or owning implementation flow.

# Required Reference

Read `references/web-test-matrix.md` completely before substantial test work.

# Core Rules

- Read applicable `AGENTS.md`, approved step/spec, implementation diff, and existing test conventions.
- For narrow test-only work that does not change production behavior or contracts, an explicitly approved short plan plus the current repository contract is sufficient; do not invent a feature workspace.
- Test observable contracts, not implementation trivia.
- Prefer pure unit tests for logic, component tests for interaction semantics, integration tests for boundaries, and real browser tests for browser behavior.
- Keep tests deterministic: control time, randomness, network, observers, viewport, and async completion.
- Cover loading, success, empty, error, retry, cancellation, race, and stale-state behavior when relevant.
- Include keyboard/focus/accessibility behavior for custom interactions.
- Preserve repository test placement and naming rules.
- Do not stage, commit, or expand production scope.

# Workflow

## 1. Build A Risk Matrix

Map each approved behavior and Definition of Done item to:

- failure mode and user impact;
- cheapest reliable test layer;
- existing reusable fixtures/helpers;
- required browser/visual evidence;
- environment dependencies and limitations.

## 2. Inspect Existing Tests

- Find nearby test patterns, setup, render helpers, network mocks, data builders, browser fixtures, and accessibility tools.
- Reuse public test utilities and avoid a parallel harness.
- Identify brittle snapshots, duplicated fixtures, or implementation-coupled assertions that the change would worsen.

## 3. Implement Focused Coverage

- Unit: pure transforms, validators, reducers/state machines, serializers, layout/math, and edge cases.
- Component: user events, visible state, keyboard/focus, semantics, async transitions, and callback contracts.
- Integration: API payloads/errors, cache invalidation, persistence, routing, and provider boundaries.
- Browser: full forms, navigation, dialogs/popovers, canvas, drag/drop, uploads/downloads, responsive behavior, and browser APIs.
- Visual evidence: approved viewport/state matrix; avoid treating screenshots as the only behavioral assertion.

## 4. Validate Tests

- Run focused tests first, then repository-required broader commands.
- Confirm the regression test fails for the original defect when that can be demonstrated safely.
- Check for leaked timers, unhandled promises, console errors, flaky timing, and shared-state pollution.
- Report exact commands, counts/scope, results, and unverified cases.

## 5. Handoff

Return changed test files, behavior covered, uncovered risks, browser evidence, production defects discovered, and any Definition of Done item still lacking evidence. Do not claim `STEP_ACCEPTED`.

# Final Check

Ensure assertions are user-meaningful, fixtures are minimal, async work is awaited, failure messages are useful, tests live in approved folders, browser coverage is risk-based, and no production behavior was changed without explicit approval.
