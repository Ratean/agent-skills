# Convergence Check

A read-only assessment of the current code against what the specification says it implements. It closes a new feature or active change and answers an on-request "check the code against the spec". This file owns the check; [execution.md](execution.md) owns step acceptance and [workspace.md](workspace.md) owns the lifecycle.

## When to Run

- **Closure**: every step of a new feature or active change is accepted, including the last step's review by the profile's review companion. Run convergence before the root becomes current truth: before marking a new feature's root implemented, or before merging an active change into the root and archiving it.
- **On request**: the user asks to check code against an active change or a root specification. Run it at any point; it needs no implementation permission.

## Scope and Evidence

Build the intent inventory from the specification only: `REQ-*`, `INV-*`, `ADR-*`, contract and model entries, `TC-*`, and `AC-*`. Bound the code scope to files named in substeps and progress records plus a search for the concepts each inventory item names. In an on-request check of an unfinished change, count items owned only by steps not yet accepted as pending rather than as findings.

Judge present code and tests, not history. Step and substep statuses, checklists, and chat summaries are claims; verify each item in code. A test counts as evidence only when its recorded run matches the current code or it ran in this check under repository test-run rules.

The check writes nothing except its result record: code, tests, specification sections, and steps stay as they are.

## Findings

Record a finding only where there is a gap. Each finding carries a `CF-*` ID under the [shared ID rules](../../spec-shell/artifacts-and-traceability.md), the source ID it traces to, a class, the code location observed, and the remaining work.

| Class | Meaning | Resolution |
| --- | --- | --- |
| `missing` | Required behavior is absent | New substeps under the normal planning and approval rules |
| `partial` | Behavior exists but does not fully satisfy the source | New substeps under the normal planning and approval rules |
| `contradicts` | Code conflicts with the specification | User decides: fix code through new substeps, or reopen the grill to change the specification |
| `unrequested` | Code does work no source calls for | User decides: keep and specify it, or remove it through new substeps |

For a root specification, the code is current truth: a finding resolves either by mechanical synchronization of the root from evidence or by a new active change when the user wants the code to move.

## Result

- Report `CONVERGED` with the counts checked, or a findings table: ID, class, source, evidence, remaining work.
- Record the date, code revision or uncommitted baseline, result, and findings in the workspace's **Tests and DoD** tab, in every configured language. A later run adds a new record and keeps earlier ones.
- The scope is ready for closure when the latest result is `CONVERGED` or the user explicitly accepted each remaining finding; record that acceptance with the finding.
