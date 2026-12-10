# Shared Requirements and Test-Case Grill

Use this protocol for full feature specifications and full ticket specifications. The calling skill owns deliverable shape, allowed open questions, workspace location, and publication or implementation permissions. Read and follow [requirements-grill-ledger.md](requirements-grill-ledger.md) for durable interview state.

# Requirements Gate

Before the gate passes, create or update only the durable ledger using the calling skill's storage rules. With a ledger embedded in a deliverable, leave all specification sections untouched. A calling skill may skip the gate only for the narrow mechanical cases it explicitly defines; skipped grills do not create a ledger.

Before interviewing:

1. Read applicable repository instructions and existing specs or ticket workspaces.
2. Inspect relevant code, contracts, schemas, configuration, tests, design evidence, runtime boundaries, and related items.
3. Build an impact map using every profile of the `spec` skill (its `profiles/` folder) applicable to the item (backend, web, mobile).
4. Separate facts that can be verified from decisions owned by the user.
5. Resolve the ledger location, resume an existing ledger for the same item or create it, and record the baseline before the first detailed decision question.

# Decision Interview

Load and follow the `grilling` skill (an external skill, installed separately) for the material user-owned decisions below, within this workflow's artifact and permission boundaries.

User-owned decisions include product behavior, scope, public contracts, global architecture and technology choices, ownership, privacy/security tradeoffs, paid dependencies, migrations, and rollout risk. Ask when evidence does not already settle such a decision. Routine local implementation choices inside confirmed behavior belong to the agent: derive class placement, naming, helpers, fixtures, mocks, and commands from repository patterns. Escalate a local choice only when its consequences cross an approved boundary; do not turn every technical choice into a question.

Build a dependency-aware decision tree from the request, verified baseline, impact map, and existing constraints. Resolve decisions that constrain later branches first. Before selecting each material decision question:

- Apply answers already present in the request, related task, or current ledger. Reopen a confirmed decision only when new evidence conflicts with it or a downstream decision changes its premise; identify that change rather than asking the original question again.
- Verify facts discoverable safely from available sources instead of asking the user to research them. Inspect existing mechanisms before proposing another endpoint, dependency, table, or worker.
- Ask only about an unresolved user-owned decision whose alternatives materially change behavior, contracts, implementation constraints, or acceptance. Record that consequence in the ledger's existing materiality field, not a new checklist in chat.
- Apply the latest exclusions and preserved behavior to every later branch, recommendation, and test case. Future extensibility does not authorize a future feature. If the requested result cannot be achieved within those boundaries, explain the concrete conflict and ask about that decision.

For example, "keep the Email API behavior unchanged" also constrains proposals about its errors and retries; it is not merely a request to retain the same URL.

For the selected question:

- Ask exactly one material decision question per turn.
- Provide a recommended answer grounded in repository evidence and state the relevant tradeoff. Verify material version/capability assumptions before recommending a technology or dependency. Use a concrete caller or user scenario when terminology alone would obscure the choice.
- Save the exact question, offered options, and recommendation as `AWAITING_ANSWER` in the ledger before presenting it, following the ledger protocol.
- Wait for the user's answer before continuing.
- Persist each substantive answer to the active ledger before asking the next question, normalized under the ledger's rule: only what the user stated or verified code proves.
- Do not use a fixed question count. Stop only when no unresolved decision can materially change implementation or acceptance under the calling skill's readiness policy.

Treat an explanation-only reply as clarification, not rejection, selection of another option, or approval. Explain the current proposal and keep its decision pending using the ledger's clarification protocol until the user actually decides.

Cover every applicable branch:

- goal, actors or callers, observable outcome, and success criteria;
- scope, exclusions, invariants, compatibility, and regression expectations;
- main, alternate, boundary, invalid, and failure/recovery behavior;
- ownership, architecture boundaries, technologies, and material alternatives;
- APIs, events, integrations, permissions, configuration, and external dependencies;
- data ownership, lifecycle, migration, backfill, rollback, and retention;
- concurrency, ordering, idempotency, cancellation, retries, and partial completion;
- performance, reliability, security, privacy, audit, and observability;
- rollout, feature flags, operational controls, and acceptance evidence.

Apply all selected domain profiles for their relevant platform-specific branches. Ask only questions that are relevant to the verified impact map.

# Behavioral Test-Case Grill

After requirement branches stabilize, derive a compact risk-based candidate matrix. Do not ask the user to invent it.

Each candidate uses a stable `TC-*` ID and records:

- requirement or invariant covered;
- behavioral purpose;
- `Given` preconditions and material data;
- `When` trigger;
- observable `Then` result;
- relevant platform, runtime, environment, or compatibility coverage;
- source: user-confirmed, repository-derived, or awaiting a decision;
- whether the case is automatable at a meaningful verification seam.

Cover relevant success, alternate, boundary, negative, authorization, failure/recovery, compatibility, concurrency, migration, accessibility, platform/runtime, and preserved-regression behavior. Add a class only when the feature exposes that risk.

- Grill only material behavior ambiguities revealed by the matrix, one question per turn. Discuss the observable expected result; permission to write test code is a separate execution concern governed by repository rules.
- Retained cases prove confirmed behavior or an evidence-backed preserved invariant. An ambiguous expected result stays a candidate for the grill. If a proposed assertion requires a new optimization or behavior, resolve that scope decision before retaining the case; calling it a test does not authorize the change.
- Where relevant, make `Then` cover required outcomes and prohibited side effects, such as preserving a manual correction during automatic reprocessing.
- Derive frameworks, mocks, fixtures, class names, test placement, and commands from repository prior art.
- Merge cases that prove the same behavior.
- Do not assert internal method order or class structure unless that structure is itself an approved contract.
- The calling skill decides whether non-automatable cases may remain as other evidence or must be omitted from `TC-*` artifacts.

# Closing the Gate

Present a compact consolidated summary containing:

- confirmed requirements and invariants;
- derived constraints and their evidence;
- explicit exclusions;
- material architecture and technology decisions;
- behavioral test-case coverage;
- any remaining unknowns allowed by the calling skill.

Generate this summary from the current ledger's active decisions, not its rejected or superseded history. Set its status to `AWAITING_CONFIRMATION` and persist the confirmation question with that exact summary before presenting it.

Ask for explicit shared-understanding confirmation. The gate passes only when the user confirms the requirements and test-case coverage, no critical decision remains, and every remaining non-critical unknown satisfies the calling skill's open-question policy.

After confirmation, set the ledger status to `CONFIRMED` and write the consolidated result into deliverable artifacts. Keep the ledger active until the calling skill's final quality gate verifies complete migration. Never copy the raw interview transcript into deliverable artifacts.
