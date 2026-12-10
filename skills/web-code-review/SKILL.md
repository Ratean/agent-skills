---
name: web-code-review
description: Review web application changes against approved behavior, repository rules, and current runtime evidence. Use for TypeScript, JavaScript, React, Next.js, Vite, Vue, Svelte, CSS, browser interactions, APIs, state/data flows, accessibility, performance, tests, visual evidence, and mandatory post-implementation acceptance. For Java or Kotlin code use `code-review` (backend) or `mobile-code-review` (Kotlin Multiplatform).
metadata:
  version: "1.0"
---

# Purpose

Find concrete regressions and missing evidence before accepting a web implementation step.

# Execution Mode

- Perform web review directly in the current session.
- In a review-only request, remain read-only. Do not edit, format, generate, stage, commit, or run commands that write project/build artifacts.
- In the mandatory post-implementation pass, explicitly report that it is a self-review; do not present it as independent acceptance.
- Review only after implementation and validation finish. Apply confirmed fixes once, then rerun the focused review locally.

# Required Reference

Read `references/review-checklist.md` completely before review.

# Inputs

Require the exact approved step or change plan, complete diff, applicable specs/design, validation commands/results, screenshot evidence, and previous findings/resolutions when this is a repeat review. If evidence is missing, report it rather than infer success.

# Review Order

1. User-visible correctness and regressions.
2. Contracts, security/privacy, data integrity, state ownership, and failure behavior.
3. Framework/runtime correctness, accessibility, responsive behavior, and performance.
4. Test quality and validation completeness.
5. Architecture, reuse, maintainability, file/folder limits, and spec/design synchronization.

# Finding Format

Lead with findings ordered by severity. Every finding includes:

- priority `P0` to `P3`;
- exact file and tight line range;
- concrete trigger or missing evidence;
- user/runtime impact;
- required correction or verification boundary.

Do not report style preferences without behavior, risk, repository-rule, or maintenance impact. Do not hide blockers in a summary.

# Acceptance Verdict

For an approved implementation step, lead with exactly one verdict:

- `STEP_ACCEPTED`;
- `FIX_REQUIRED`;
- `VALIDATION_REQUIRED`;
- `SPEC_SYNC_REQUIRED`;
- `USER_DECISION_REQUIRED`.

`STEP_ACCEPTED` requires:

- every Definition of Done item is supported by current evidence;
- no unresolved actionable finding remains;
- required automated validation passed;
- UI-changing work has `DESIGN_APPROVED`, current browser evidence, and `VISUAL_ACCEPTED`, and passes the local self-review's visual, responsive, interaction, and accessibility checks;
- specs/design match implemented reality;
- no unrelated changes or hidden scope expansion remain.

For ordinary review requests without a spec step, present findings first and state whether blockers exist; do not invent gate artifacts.

# Review Workflow

## 1. Establish Scope

- Read applicable `AGENTS.md` and determine the exact diff window.
- Separate pre-existing working-tree changes from the reviewed implementation.
- Map changed files to approved requirements and exclusions.

## 2. Inspect Contracts And Runtime

- Trace data from input through validation, state/cache, API/persistence, rendering, and errors.
- Inspect route/reload/deep-link, async cancellation/races, stale state, cleanup, and SSR/hydration boundaries where relevant.
- Check authentication/authorization, sensitive data, uploads/downloads, third parties, and error disclosure.
- Verify responsive, keyboard, focus, semantics, reduced motion, overflow, loading, empty, error, and recovery behavior.

## 3. Inspect Tests And Evidence

- Verify tests would fail for the relevant defect and assert observable behavior.
- Match tests and browser evidence to every changed risk surface.
- Check exact command results, console/network status, screenshots, and unverified environments.
- For a UI-changing step, this review issues the visual verdict: review the current screenshot manifest and browser evidence directly against the approved design with the `web-product-design` visual validation checks, and record one of its visual verdicts (`VISUAL_ACCEPTED`, `VISUAL_FIX_REQUIRED`, `SCREENSHOT_REQUIRED`, `DESIGN_SYNC_REQUIRED`, or `USER_DECISION_REQUIRED`) in the step DoD before the step verdict. A separate visual reviewer is not required.
- Do not treat build success as proof of browser behavior.

## 4. Inspect Structure And Reuse

- Search for duplicated components, CSS, hooks, helpers, query logic, validation, and fixtures.
- Check component/state ownership, public API design, file size, folder responsibility, dead code, and unrelated refactors.
- Apply existing React/component/performance guidance when relevant; do not impose a foreign architecture.

## 5. Return The Verdict

- Findings first, then open questions/assumptions, then a short evidence summary.
- If no issues are found, state that clearly and name residual test/runtime risk.
- In review-only mode, report fixes to the user or owning implementation workflow and remain read-only.

# Final Check

Ensure every claim is grounded in the current diff, code, spec/design, or explicit validation evidence. Never approve missing or stale evidence.
