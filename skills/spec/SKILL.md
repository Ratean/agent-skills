---
name: spec
description: Write and maintain feature specifications as one self-contained HTML document per feature or active change, for backend, web, and mobile (Kotlin Multiplatform) projects, including full-stack features. Use for new features, active changes, requirements and test-case grilling, reviewable implementation plans, executing an approved plan one authorized substep at a time, synchronizing a spec with implemented behavior, or checking code against a spec. Never starts coding automatically.
metadata:
  version: "2.3"
---

# Purpose and Boundaries

Own the feature specification and its implementation handoff. Use `ticket-spec` when the deliverable is a tracker task description instead. This skill replaces the former `web-spec` and `mobile-spec` skills; their platform rules live in the profiles.

Read [workflow boundaries](../spec-shell/workflow-boundaries.md) for required gates, overridable defaults, canonical rule owners, and explanations of unexpected stops. `<spec-shell>` below is the `spec-shell` skill directory next to this skill.

- Maintain one self-contained `spec.html` per feature or active change. Keep all specification records in it; create no companion Markdown.
- Write every prose text in each language of the [configuration](../spec-shell/configuration.md) `languages` key (default English only); read the merged configuration with `python3 <spec-shell>/scripts/html_shell.py config <spec-directory>`. Keep identifiers, paths, APIs, and commands unchanged in every language.
- Ground requirements and design in user decisions or verified repository evidence. Never invent behavior, screens, analytics, contracts, fields, permissions, dependencies, supported platforms or browsers, persistence, or deployment requirements to fill a template. Prefer existing architecture, libraries, design system, and test tooling.
- Keep root specifications as implemented truth once the feature exists; describe planned changes in a separate active delta.
- A new feature, active change, or substantial update requires the requirements and test-case grill. Until shared-understanding confirmation, write only the durable ledger inside the HTML; leave all reviewed specification sections unchanged.
- Skip grilling only for mechanical corrections or synchronization of already approved behavior with no new requirement or design decision, or for the narrow case a selected profile defines.
- A non-critical unknown may remain only with explicit user acceptance and only if platform/runtime behavior and every implementation step stay unambiguous. A critical unknown blocks readiness.
- UI-changing work follows the approved design. Specification approval is not permission to implement; implementation proceeds one separately approved substep at a time unless the user names a broader scope.

# Select Profiles

Inspect the repository and select every profile whose surfaces the feature changes. A full-stack feature selects several and applies each to its own surfaces in the same `spec.html`.

| Profile | Use for |
| --- | --- |
| [backend](profiles/backend.md) | Services, workers, APIs, events, persistence, and general service-oriented features |
| [web](profiles/web.md) | Browser applications and web frontends |
| [mobile](profiles/mobile.md) | Kotlin Multiplatform and Compose Multiplatform Android/iOS apps |

A profile adds analysis targets, grill branches, test-case classes, artifact content, planning guidance, and execution companions. It adds no workspace or approval of its own. Do not carry one profile's defaults into another surface. Record the selected profiles in the ledger state.

# Load by Phase

Read the relevant references when entering a phase, not the entire bundle at startup. On resume, load current state and the references for the current phase; do not repeat completed gates without a material change.

| Phase | Required context |
| --- | --- |
| Repository analysis | Selected profiles, repository instructions, relevant code and existing feature artifacts |
| Requirements and test-case grill | [shared interview](../spec-shell/requirements-and-test-grill.md), [durable ledger](../spec-shell/requirements-grill-ledger.md), the identifier rules in [shared artifacts](../spec-shell/artifacts-and-traceability.md) |
| Workspace routing, ledger storage, drafting, or migration | The relevant sections of [workspace.md](references/workspace.md); [shared artifacts](../spec-shell/artifacts-and-traceability.md) when drafting |
| New or substantially changed UI | [Design and visual evidence](references/workspace.md#design-and-visual-evidence) and the profile's design companion |
| Designing a new or revised API, event guarantee, or database schema | The relevant guidance of the `contract-and-schema-design` skill |
| Step planning | [implementation-steps.md](references/implementation-steps.md), the profiles' planning sections, confirmed behavior and verification seams |
| Self-review and final approval | [quality-gate.md](../spec-shell/quality-gate.md), current artifacts, and shared feature readiness/revision rules |
| Authorized implementation or resume | [execution.md](references/execution.md), the profiles' execution sections, current approval/progress, one frontier step and its linked sections |
| Checking code against a specification, on request or at change closure | [convergence.md](references/convergence.md), the specification's inventory IDs, and the code they name |

Load `grilling` (an external skill, installed separately) through the shared interview. Load coding, testing, and review companions only through authorized execution. Archived grills are provenance, not routine implementation context.

# Workflow

## 1. Route and Establish the Baseline

Determine whether the request is spec-only, an update, authorized implementation, or a narrow case outside this workflow. Inspect the repository's instructions, `spec/`, related contract repositories, and the impact map of each selected profile.

- New feature: `spec/<feature-slug>/spec.html`.
- Existing feature: verify the root against current code and tests, then use `spec/<feature-slug>/changes/active/<change-slug>/spec.html` for a new delta.
- Existing Markdown specifications, including the multi-file workspaces of the former web and mobile workflows: follow the [legacy rules](references/workspace.md#legacy-specifications).
- Existing active work: resume its ledger or approved revision and progress rather than creating a duplicate.

A stale root baseline must be synchronized from evidence or recorded as a prerequisite before finalizing the delta. While grilling is open, record that evidence in the ledger only. Split separate feature workspaces only for genuinely independent scopes, not technical layers or platforms.

## 2. Confirm Requirements and Behavioral Cases

Use the shared grill with the selected profiles. Resolve routing first, then create or resume the ledger before the first material question. Follow its write-before-asking, answer-persistence, supersession, and compaction-recovery rules.

Grill user-owned behavior, global technical choices, and ambiguous expected test results; derive routine local details and test mechanics from repository prior art. Record each profile's platform/runtime coverage for every applicable `TC-*`.

Present the ledger's consolidated requirements, exclusions, material decisions, test-case coverage, and accepted unknowns for explicit shared-understanding confirmation. Do not draft spec or design deliverables before that gate passes.

## 3. Draft the Workspace, Design, and Step Map

Stamp the shell and compose the pages from its components under the [authoring rules](references/workspace.md#presentation-and-authoring). Choose tabs and subsections from confirmed scope and the [section presence rules](references/workspace.md#section-presence). Refer to unchanged dependencies where needed without copying their descriptions or adding no-change placeholders.

For relational changes, build and check the [scope-wide database overview](../spec-shell/artifacts-and-traceability.md#html-database-overview): one interactive ERD and the complete migration SQL beneath it when applicable.

For new or substantially changed UI, run the [design step](references/workspace.md#design-and-visual-evidence) and obtain `DESIGN_APPROVED`. A material decision discovered during design returns through the grill before deliverables change.

Define verification seams before deriving the step graph with `implementation-steps.md`. Choose delivery boundaries, blockers, and detailed intermediate substeps from the graph, not an arbitrary step count. Present the workspace and step map, including delivered behavior, blockers, frontier, and substep granularity, for user confirmation; that confirmation may be part of final specification approval and need not create another approval round.

Keep expected implementation paths within their substeps. Link authoritative entries instead of copying them. Write coherent sections without imposing a fixed authoring sequence.

## 4. Self-Review and Obtain Final Approval

Run the shared quality gate. Additionally check:

- root baseline versus active delta, and the root synchronization plan;
- only applicable tabs, subsections, and links remain, and the document carries the approved shell; run the [HTML checks](references/workspace.md#html-self-review);
- each selected profile's surfaces: for web, responsive/accessibility states, browser/runtime coverage, rendering, and deployment impact; for mobile, shared/platform boundaries, Android/iOS parity and intentional differences, lifecycle, concurrency, offline, permission, accessibility, and failure behavior;
- required `DESIGN_APPROVED` and the planned risk-based visual evidence for UI work;
- typed delivery steps, justified exceptions, necessary blockers, external prerequisites, and a valid execution frontier;
- fresh-context fit, detailed small substeps, and step-level tests, validation, risks, and acceptance;
- each substep's single review question, concrete files and changed parts, credible size estimate, and justified exceptions under [planning size and self-review](references/implementation-steps.md#planning-size-and-self-review);
- every retained `TC-*` mapped to a verification seam and at least one implementation step, with evidence-based per-step DoD.

Use `READY_FOR_APPROVAL`, `REVISION_REQUIRED`, or `USER_DECISION_REQUIRED`. Correct findings within confirmed scope and rerun focused self-review once; return material user-owned decisions to the grill and reconfirm the revised understanding before editing deliverables. Report remaining findings without starting another review process.

[Show the reviewed document in the conversation](../spec-shell/html-review-shell.md#showing-the-document) with a concise revision summary. Record `SPEC_APPROVED` only after the user explicitly approves that revision. Verify ledger mapping and archive it in the same HTML. Do not repeat an unchanged recorded approval.

Spec-only drafting ends with the reviewed document and a request for any outstanding approval. It does not require code, executed tests, screenshots of an unimplemented feature, or completed implementation steps.

## 5. Execute Only When Requested

Use `execution.md` only when implementation is authorized and the current revision is approved. Check any reopened ledger, blockers, and persisted substep progress first.

Default to one approved substep: name it and its plan, implement and report only its diff, then stop for the next approval. An explicit user instruction naming a broader scope authorizes that scope; approval of a specification or plan alone does not.

After the last step is accepted, run the convergence check. Once the change is ready under its result, synchronize root truth and archive the whole change, including its grill history and progress. Follow the workspace lifecycle; never delete history as cleanup.
