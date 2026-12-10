# Implementation Steps

Read when planning or revising the Steps tab of a `spec.html`, together with the planning sections of the selected profiles. Read legacy Markdown steps as evidence; write the current plan and progress only in HTML. For execution and resume, use [execution.md](execution.md). Shared requirement IDs and verification seams come from [artifacts-and-traceability.md](../../spec-shell/artifacts-and-traceability.md).

# Derive the Step Graph

Choose the number of steps from the verified impact map, observable behavior, and dependencies, not a target count.

1. Map affected runtime paths, contracts, data/state, permissions, integrations, configuration, UI, platforms, tests, and rollout using the selected profiles.
2. Select meaningful verification seams and existing repository prior art for each behavior before planning steps. Every retained `TC-*` must map to a seam and at least one step.
3. Group surfaces that jointly deliver one narrow observable behavior into a `Tracer bullet`, across layers, platforms, and profiles. Contract, migration, data, state, UI, client, and tests are usually substeps of that delivery, not separate top-level steps.
4. Record only real blocking edges. Separate external prerequisites, such as `DESIGN_APPROVED`, a third-party contract, credentials, a flag, or an environment, from step dependencies. A step is on the execution frontier when its blockers are complete and its prerequisites hold; chronology alone is not a blocker.
5. Decompose each step into small ordered intermediate diffs using the substep review criteria below. A complete step must fit a fresh agent context containing that step, its linked artifacts, and relevant code, without unrelated later work. Context fit does not establish that a substep is small enough for human review.

If an unresolved decision would materially change the graph, such as local versus remote processing, persisted versus transient data, ownership, or dependency strategy, do not number steps. Show only named provisional workstreams, explain which decision unlocks each, and return the decision to the grill.

## Step Types

| Type | Use and required justification |
| --- | --- |
| Tracer bullet | Default: a narrow complete path through the affected layers and platforms, proven through its selected seam |
| Expand | Add a backward-compatible new form alongside the old when one compatible delivery is insufficient |
| Migrate | Move one bounded package, module, consumer group, data set, or traffic slice; blocked by Expand |
| Contract | Remove the old form; blocked by every required migration and its evidence |
| Required refactor | Behavior-preserving prerequisite with evidence that the approved change cannot be implemented safely or verified through the existing structure |
| Integration verification | Combined evidence that genuinely cannot be obtained in preceding delivery steps |

Use `Expand -> Migrate -> Contract` for wide incompatible changes. Name the reason for every non-tracer-bullet step; opportunistic cleanup is not a prerequisite.

Split a step when it contains independently observable outcomes, weakly related modules, different blockers, rollout risks, or review owners, exceeds one fresh context, or still produces broad mixed substep diffs.

Merge proposed top-level micro-steps when they offer no standalone review value or useful step-level validation, merely create scaffolding for the next tiny change, or separate tests from the behavior they prove. This rule does not merge useful intermediate substeps merely because they do not compile or deliver independently. Do not merge distinct delivery outcomes merely because they touch the same layers. One step is valid for a cohesive local change; any larger count must be justified by the graph.

Bad top-level plans include a sequence of layers without independent delivery value, and `Implement the whole feature` without a bounded outcome. These construction details may be valid substeps.

# Substep Detail

A step delivers complete behavior; a substep is an intermediate diff organized around one concrete review question, not an independently complete or validated result. Name the specific rule, mapping, method change, state transition, or handling branch being reviewed. Sharing a file, package, layer, or component does not make several concerns one reviewable change. Include:

- a concrete title;
- **Review boundary**: the one concrete change the reviewer should assess;
- **Expected size**: primary files and an approximate range of substantive manually changed lines, with an exception rationale when needed;
- **Changes**: two to six precise local actions serving that review question, not whole components hidden behind action verbs; the action count is not a code-size limit;
- **Expected files**: verified existing paths or proposed new paths, with the affected methods, rules, mappings, components, or branches, and the source set or platform where the profile asks for it; a package/module name alone is not enough;
- **Out of scope**: what remains for later substeps or outside scope.

## Planning Size and Self-Review

Apply these criteria while drafting and self-reviewing the specification, not as execution-time size checks or automatic replanning rules:

- Normally plan one to three primary files and no more than roughly 150-200 substantive manually changed lines per substep. This is a planning guide, not a minimum, a quota to fill, or a guarantee of reviewability. Estimate additions plus removals rather than net growth; include manual test code when it belongs to the substep.
- Split mixed concerns even below that size. A short change combining parsing, persistence, duplicate handling, and retry policy is not one review question just because it fits one file.
- Split an oversized candidate during spec preparation, or explain in its expected-size line why a cohesive exception remains reviewable. Make the exception visible in the normal specification approval; do not add a separate approval round. Count supporting edits honestly rather than hiding them behind the primary-file estimate.
- Keep generated output and bulk formatting separate from behavior changes and identify their footprint separately. Do not use mechanical output to obscure a large manual change.
- At spec self-review, check the review question, concrete paths and changed parts, exclusions, credible size estimate, and any exception against repository evidence. An unsupported estimate, broad component-sized action, or unrelated concern requires revising the planned substeps before marking the spec ready.

For example, one substep called "Implement message processing" with parsing, storage, duplicate detection, retries, and consumer wiring is too broad. Separate those review concerns into bounded intermediate diffs inside the same delivery step. Do not impose a fixed substep count or turn each concern into a separate top-level delivery.

## Intermediate Result

Link contract/model/design sections rather than duplicating them. Promote a substep only when it delivers independently verifiable behavior, has different blockers, an independent rollout, or materially different risk, evidence, or review ownership. Crossing a technical layer, source set, or platform alone is not a reason.

Do not require per-substep compilation, tests, validation commands, browser or device checks, risks, or Definition of Done. These belong to the containing step. A tiny step may have one substep, still with a concrete multiline description. Test changes may be an intermediate diff, but test coverage and acceptance remain defined once at step level.

# Step Section Shape

For each delivery step, use an addressable section (for example `STEP-01`) with an ordered list of expandable substeps (for example `01.1`). Keep issued IDs stable and keep execution metadata in the same HTML specification.

- **Delivery:** observable outcome, type/exception rationale, scope and exclusions, linked requirements or invariants, and the verification seam with its existing/new status and prior art or justification.
- **Dependencies:** real blocking steps and reasons, external prerequisites, the frontier entry condition, current frontier or next action, and links to the spec, design, and code context a fresh agent needs.
- **Execution state:** current revision and its approval link, starting commit/ref or described dirty baseline, and step status (`PENDING`, `IN_PROGRESS`, `AWAITING_ACCEPTANCE`, `COMPLETED`, or `BLOCKED`).
- **References:** authoritative requirement, flow, contract, model, or design IDs affected by the step. Omit non-applicable groups and links.
- **Verification and acceptance:** linked `TC-*`, automated scenarios and step-level commands, browser/device/visual evidence where a profile requires it, required spec/design synchronization, accepted unknowns that touch the step, applicable risks and rollback, and each DoD criterion. Each DoD row is one independently checkable criterion with its required evidence, never a generic "feature works" or "tests pass". The acceptance record gives each row's result (`Pending`, `Passed`, `Failed`, `Not verified`) and actual evidence, never prefilled, plus the step review verdict. Record permission to run checks, final review, and acceptance separately from planned checks.
- **Each substep:** one review question, estimated size, two to six local actions, expected file paths and specific changed parts, exclusions, predecessor if needed, status and exact execution permission, and the resulting diff or outstanding work. Use the criteria in [Substep Detail](#substep-detail). An unresolved material decision follows the grill; no placeholder action or fabricated progress.

Substep status is `PENDING`, `IN_PROGRESS`, `COMPLETED`, or `BLOCKED`. `COMPLETED` means only that the intermediate diff exists and matches the authorized scope. Compilation, tests, and acceptance belong to the step. Keep one source for approval and results; derive the step map from persisted step/substep state.
