---
name: web-development
description: Implement and refactor approved production web application changes in TypeScript and JavaScript frameworks. Use for React, Next.js, Vite, Vue, Svelte, browser APIs, state/data flows, forms, routing, accessibility, performance, responsive UI, and frontend integrations after scope and required design/spec gates are approved.
metadata:
  version: "1.0"
---

# Purpose

Implement approved web behavior safely, in sympathy with the existing repository, without expanding scope or duplicating architecture and UI patterns.

# Execution Mode

- Execute web implementation directly in the current session.
- The current session owns focused tests required by the approved implementation and applies `web-test` guidance directly.
- When a material decision is unsafe inside approved scope, stop and ask the user.

# Required Reference

Read `references/implementation-checklist.md` completely before substantial implementation.

# Supporting Skills

Load only relevant existing guidance:

- `vercel-react-best-practices` for React/Next.js rendering and performance;
- `vercel-composition-patterns` or `web-component-design` for component API/refactor work;
- `frontend-design`, `design-system-patterns`, and `interaction-design` for approved UI work;
- `playwright` or browser control for real interaction verification.

# Preconditions

- Read applicable `AGENTS.md` and repository docs.
- Confirm approved scope, exclusions, design/spec status (the feature's `spec.html` from the `spec` skill, web profile, when one exists), and user mutation approval.
- Re-read current code; do not implement from stale spec assumptions.
- Inspect nearby owners, shared components/styles, hooks, helpers, and tests before adding code.

For narrow fixes without a feature spec, an explicitly approved implementation plan plus existing repository contract is sufficient.

# Implementation Rules

- Preserve existing architecture, public contracts, and source-of-truth boundaries.
- Keep strict TypeScript; do not hide uncertainty with `any`, unchecked casts, or broad non-null assertions.
- Reuse existing shared components, styles, hooks, query keys, validators, and operations.
- Keep server/client boundaries, effect ownership, cancellation, race behavior, and stale-data handling explicit.
- Preserve keyboard, focus, semantics, reduced-motion, responsive, loading, empty, error, and recovery behavior.
- Avoid derived state duplication and synchronization effects when values can be calculated or owned once.
- Follow the existing project's structure first, then the layout named by `structure.web` in the [configuration](../spec-shell/configuration.md). Without either, group code by feature and keep shared UI, data access, and utilities in clearly named shared areas.
- Keep files and folders within repository organization limits; split by responsibility before adding new duties to oversized owners.
- Do not modify tests, specs, generated files, dependencies, or configuration outside approved scope.
- Do not stage, commit, or push unless explicitly requested.

# Workflow

## 1. Establish The Change Boundary

- Map approved requirements to current owner modules and existing patterns.
- Identify contract, state, rendering, interaction, accessibility, performance, and runtime risks.
- List exact production files expected to change and explicit exclusions.
- Stop with `USER_DECISION_REQUIRED` if implementation requires an unapproved public contract, dependency, migration, security posture, or user-visible decision.

## 2. Implement Cohesively

- Put pure behavior in focused helpers where it improves testability and ownership.
- Keep network calls in existing API/data layers and use established cache/query conventions.
- Keep forms, validation, and errors aligned with backend contracts and repository patterns.
- For UI, implement approved responsive states and reuse existing visual/motion contracts.
- For browser-only behavior, guard SSR/hydration and lifecycle boundaries where applicable.
- Keep unrelated refactors out; make prerequisite sharing refactors explicit and behavior-preserving.

## 3. Implement Focused Tests

Add or update the focused unit, component, integration, or browser coverage required by the approved change. Keep test ownership and placement aligned with the repository. Execute separately approved test-only work directly in the current session.

## 4. Validate

Run repository-prescribed checks and the risk-based matrix from the approved step:

- format/lint/typecheck;
- focused and full relevant tests;
- production build;
- browser flow and console/network inspection;
- responsive screenshots and accessibility checks for UI changes;
- bundle/performance/runtime checks when affected.

Report exact commands, results, and unverified surfaces.

## 5. Review Handoff

Return:

- implemented scope and changed owner modules;
- contracts preserved or intentionally changed;
- exact validation evidence;
- screenshot manifest for UI work;
- known limitations and remaining risks;
- spec/design synchronization impact;
- pending `VISUAL_ACCEPTED` and `STEP_ACCEPTED` gates.

# Final Check

Review the diff for scope, duplication, TypeScript soundness, React/framework correctness, accessibility, responsive behavior, runtime boundaries, error states, tests, oversized files, and unrelated changes. Do not self-approve the step.
