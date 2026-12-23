---
name: ticket-spec
description: Draft, review, and publish self-contained Jira tasks and Trello cards from one HTML per full task or Epic, written in the configured document languages. Use explicit quick mode for a fileless title and short description; otherwise require a repository-grounded requirements/test-case grill. Requires separate item-specific publication permission. Does not plan implementation steps or write code.
metadata:
  version: "1.1"
---

# Purpose and Boundaries

Own the task description, not implementation. Preserve every confirmed requirement, material technical decision, contract, model, automated test case, and acceptance criterion needed by the executor.

Read [workflow boundaries](../spec-shell/workflow-boundaries.md) for required gates, overridable defaults, canonical rule owners, and explanations of unexpected stops. This does not add a grill or files to quick mode.

- `ticket.html` is the only full-ticket deliverable and the exact source for every language listed in the [configuration](../spec-shell/configuration.md) `languages` key (default English only; read it with `python3 <spec-shell>/scripts/html_shell.py config <workspace>`, where `<spec-shell>` is the `spec-shell` skill directory next to this skill). Keep only the grill and workflow state in private Markdown. Preserve code identifiers, paths, APIs, and technology names in every language.
- Full tasks contain no unresolved questions, implementation steps, substeps, or ordered implementation checklists.
- Only automatable scenarios become `TC-*`. Non-automatable requirements remain requirements and acceptance criteria, not manual test cases.
- Epic and every child are independently grilled, self-contained, reviewed, content-approved, and separately authorized for publication.
- A task, content approval, or publication never authorizes code changes or unrelated remote mutations.

# Select the Mode

Quick mode applies only when the user explicitly requests it. Otherwise use full mode; never infer quick mode from apparent simplicity.

## Explicit Quick Task

Produce one variant per configured language, each containing only a title and short description from the user's supplied information. For an explicitly scoped existing-field update, provide only that field in each language. Do not analyze repository completeness, ask requirements questions, grill, self-review, add unsolicited sections/metadata, or create local files. Add details only when explicitly requested.

Show the text in chat. For publication or an existing-item update, follow [publication.md](references/publication.md), including approval, destination, freshness, and failure rules. These safety checks do not turn the quick task into a full workflow; it remains fileless, including during recovery.

## Full Task or Epic

Use the phase-specific workflow below. Importing or substantially updating an existing remote task goes through the full analysis and grill, not a verbatim copy. Continuing an unchanged local task resumes its current phase instead of repeating completed gates.

# Load by Phase

Do not load every reference at startup. Read only applicable sections and profiles.

| Phase | Required context |
| --- | --- |
| Ownership and repository analysis | Repository rules, existing item/workspace, applicable domain profiles below |
| Requirements and test-case grill | [shared interview](../spec-shell/requirements-and-test-grill.md), [durable ledger](../spec-shell/requirements-grill-ledger.md), identifier rules in [shared artifacts](../spec-shell/artifacts-and-traceability.md) |
| Full artifact drafting | Applicable [workspace templates](references/ticket-workspace.md) and [shared artifacts](../spec-shell/artifacts-and-traceability.md) |
| Epic decomposition or global changes | Epic sections of [ticket-workspace.md](references/ticket-workspace.md) |
| Self-review | [quality-gate.md](../spec-shell/quality-gate.md), current artifacts and ticket-specific checks below |
| Content approval, publication, or recovery | [publication protocol](references/publication.md), current `ticket.html` and private `workflow-state.md` |

Select every profile of the `spec` skill applicable to this item's target repositories and affected surfaces:
- backend/general service: [backend](../spec/profiles/backend.md);
- web: [web](../spec/profiles/web.md);
- Kotlin Multiplatform/mobile: [mobile](../spec/profiles/mobile.md).

Use their analysis, grill, test-case, and artifact sections. Profiles add analysis, design constraints, and risk coverage, not feature-spec workspaces, step planning, execution, or publication permissions. A cross-service Epic uses the union of its applicable profiles; each child selects its own, without loading unrelated sibling profiles.

# Full Workflow

## 1. Establish Ownership and Baseline

Inspect repository instructions, existing local workspaces, and remote content when accessible. Separate the workspace owner from affected code repositories:
- a single-repository standalone task belongs to that repository;
- a cross-repository standalone task or Epic needs one explicitly confirmed owner;
- every Epic child stays under the Epic's owner repository, even when it targets another service.

Use `<owner-repository>/spec/tickets/<ticket-slug>/`, or an Epic root with children under `tasks/<ticket-slug>/`. Keep slugs stable and store remote IDs as metadata. Do not duplicate an existing workspace.

Read the applicable repository instruction files (such as `AGENTS.md`) from owner and targets, analyze the real project through the selected profiles, and record verifiable facts rather than asking the user for them. For an existing remote item, retain its identity and a comparable baseline of fields to be updated; before the grill passes, store this only in the ledger.

## 2. Confirm Requirements and Test Cases

Create or resume the item's `requirements-grill.md` before the first material question. Follow the shared protocol for saving exact questions before asking, faithful answers, supersession, recovery, and explicit confirmation of requirements plus test coverage.

Grill user-owned behavior, global architecture/technology decisions, and ambiguous expected results. Derive routine local choices from repository evidence. Full readiness permits no unresolved questions.

While the gate is open, the ledger is the only writable workspace file. A reopened decision blocks affected old approvals even before artifact status can be updated.

## 3. Resolve Task Size and Epic Scope

Propose a split when one task cannot fit a fresh executor context or one coherent reviewable result, or spans independent outcomes, weakly related modules, different blockers, rollout risks, or owners. Do not split by technical layers or split automatically.

Obtain explicit approval of the Epic/task map, then use the Epic lifecycle in `ticket-workspace.md`. Global confirmation does not confirm child requirements. A child that changes global truth returns through the Epic grill before affected artifacts are rewritten.

## 4. Draft and Self-Review

After shared-understanding confirmation, stamp the [required HTML shell for the project](references/ticket-workspace.md#html-review-format) and compose the pages from its components. Build one standalone HTML and initialize private workflow state. Put the equivalent title and description for each configured language in the [canonical content block](references/ticket-workspace.md#exact-title-and-description). Render and copy from that block. Keep every child self-contained and omit empty or unaffected sections.

For relational changes, build and check the [task-wide database overview](../spec-shell/artifacts-and-traceability.md#html-database-overview): one interactive ERD and the complete migration SQL beneath it when applicable.

Run the shared quality gate and [HTML self-review](references/ticket-workspace.md#self-review-and-existing-workspaces). Check fidelity to the selected template, complete confirmed content, title and body parity between the rendered HTML, copy actions, and extracted values, suitability of automated cases, scope, and absence of private records. No separate publication files are produced.

End self-review with exactly one internal verdict, the quality gate's outcomes: `READY` (all applicable checks pass), `REVISION_REQUIRED` (a gap can be corrected within confirmed scope), or `USER_DECISION_REQUIRED` (a material ambiguity, contradiction, or scope decision remains). `READY` is not content approval.

Keep readiness and approval evidence in private workflow state, never in shareable artifacts. Fix review gaps within confirmed scope and review again; return material decisions to the grill.

## 5. Obtain Approval and Publish Only with Permission

[Show only the HTML in the conversation](../spec-shell/html-review-shell.md#showing-the-document) with a concise summary for review. Follow the [publication protocol](references/publication.md) for exact-content approval by language, in-place private ledger archive, separate permission to publish one item, pre-write freshness comparison, and verified outcome.

Before resuming, read local service state and any active item ledger; for a child, also check its parent Epic for an affected reopened decision. Never infer missing approval from a status label, archived grill, or existing remote key. An unfinished or uncertain publication attempt requires read-only reconciliation before any new mutation.

Drafting ends when the quick text is shown or the full workspace is internally ready and shown for review. Publication ends only after the independently authorized remote operation is verified. Do not publish another Epic item or retry a mutation under the same consumed permission.
