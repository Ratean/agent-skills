# Execute or Resume an Approved Specification

Read only when implementation is requested; a spec-only request never runs this phase. This file owns execution permissions and progress; [implementation-steps.md](implementation-steps.md) owns planning and step contents, and each selected profile names its coding, test, and review companions. Apply repository instructions and the shared [workflow boundaries](../../spec-shell/workflow-boundaries.md).

# Establish Current State

Before changing code, including after compaction:

1. Read the active change or new-feature `spec.html` revision and approval record with the [spec reader](workspace.md#presentation-and-authoring): `state` first, then `find` for the frontier step. If the item predates HTML, read its existing records and follow the [legacy rules](workspace.md#legacy-specifications) before recording progress. Apply the [feature readiness and approval rules](../../spec-shell/artifacts-and-traceability.md#feature-readiness-and-user-approval); `READY_FOR_APPROVAL` is not `SPEC_APPROVED`.
2. Check the active ledger in the HTML. If it reopens a material decision or invalidates the current approval, return to that grill; do not implement from the old `SPEC_APPROVED` label. Do not routinely load archived grills.
3. Select a frontier step: all declared blockers complete and external prerequisites satisfied. Follow the approved order unless the user selects another unblocked step.
4. Read only that step's persisted status, substep approval/results, and applicable linked sections. Inspect current code and diff before relying on the recorded progress or chat summary. Preserve unrelated user changes and leave blocked or later steps untouched.

For `IN_PROGRESS`, determine what is already implemented and what remains; do not reapply it blindly. Verify a recorded `COMPLETED` substep against current code before moving on. If evidence is incomplete, record the actual state and resolve only the uncertainty that affects safe continuation. Never reconstruct missing user approval from code presence or a status label.

For an older approved step without progress fields, add only the minimal state in HTML using verified evidence. This mechanical addition is not approval and does not authorize a redesign of the spec.

# Permission Boundary

A step is a planning container. One ordered substep is the smallest unit of approval, implementation, and report.

- Approval of the specification, the step map, or a step plan does not approve any substep. Only an explicit user instruction naming a broader scope, such as several substeps or a whole step, authorizes it; record that scope faithfully, keep its intermediate diffs and progress separately reviewable, stop at its boundary, and do not request duplicate approval for work it already covers. Stricter repository rules still apply.
- Before coding, name the exact next substep and present its plan: review question, actions, files, and exclusions. Obtain explicit permission unless an existing user instruction already authorizes that exact substep and revision.
- Step-level test writing, validation, and review also require applicable authorization. Permission for one production-code substep does not authorize a later test-code block. Identify whether the user's existing scope includes step acceptance; if not, request it when the step reaches that point.

# Execute One Authorized Substep

1. Persist the actual permission evidence and mark the substep and its step `IN_PROGRESS` before coding. Record the initial commit/ref or existing uncommitted baseline without creating commits or reverting user work.
2. Implement only that substep with the profile's companion skills. Do not widen it.
3. Compare the resulting diff with the substep's planned actions and exclusions. Record the changed files and outcome, then mark it `COMPLETED`, or retain `IN_PROGRESS`/`BLOCKED` with the actual remainder and reason.
4. Report only that substep's diff and stop for approval of the next one, unless an explicit broader scope covers it. Do not impose compilation, tests, or full acceptance after every substep.

If implementation exposes work missing from the approved specification, stop and report the discrepancy. Do not widen the substep or edit the specification to match the code. A new material requirement or design decision reopens the shared grill: persist it, reconfirm the changed understanding, then synchronize all affected artifacts, increment the semantic revision, rerun self-review, and obtain the affected final and execution approvals. An individual answer alone does not close that gate, and deliverables stay unchanged while it is open. Mechanical synchronization of already approved behavior creates no new decision or revision.

# Accept the Containing Step

A step is complete only after all its substeps, plus its step-level tests, validation, and review, pass. After the last substep, set the step to `AWAITING_ACCEPTANCE` and, within authorized scope:

- implement any remaining tests the step specifies;
- run its required compilation and validation, including browser, device, or visual evidence the profiles require; record exact commands and observed results, since "tests pass" without command and scope is not evidence;
- apply the profile's review companion to the complete step diff, accounting for the starting baseline, the approved behavior, affected spec/design sections, and the step DoD; for a UI-changing step it also issues the visual verdict (`VISUAL_ACCEPTED` or another visual verdict the design companion defines) against current screenshots;
- evaluate every DoD row with actual evidence and record one verdict: `STEP_ACCEPTED`, `FIX_REQUIRED`, `VALIDATION_REQUIRED`, `SPEC_SYNC_REQUIRED`, or `USER_DECISION_REQUIRED`. Local self-review is not independent acceptance.

Apply confirmed findings within authorized scope once, rerun focused validation and self-review, and report remaining findings or unverified evidence honestly. Broaden or repeat checks only for new changes, failures, unresolved concerns, or required repository evidence.

Mark the step `COMPLETED` only when required evidence and review pass under repository rules, spec/design sections are synchronized with accepted reality, and any required user acceptance is recorded. A blocked or unavailable check is not a pass: record the limitation and do not start the next step unless the user explicitly accepts the documented residual risk. Keep the step map synchronized with this state.

When the last step of a new feature or active change is accepted, run the [convergence check](convergence.md) on its whole scope. When it is ready under its result, follow the [lifecycle](workspace.md#workspace-and-lifecycle): merge implemented truth into the root specification and archive the whole change, including grill history, approval evidence, design, evidence, and step progress. Repair affected links after moving. The archive is provenance, not the new feature baseline.
