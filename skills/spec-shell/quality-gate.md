# Shared Specification Quality Gate

Run this gate after all required artifacts are coherent and before the calling skill records approval, offers publication, or allows implementation.

# Review Checklist

Verify that:

- when the workflow required grilling, an active ledger exists before final approval or its approved archived successor exists afterward, in the calling skill's storage and following [requirements-grill-ledger.md](requirements-grill-ledger.md);
- every current confirmed grill decision appears in the deliverable; rejected or superseded history is not revived as a current requirement;
- when grilling was required, every `CONFIRMED` or `DERIVED` ledger entry maps to a final artifact or an explicit justified `Not applicable`, and every final requirement or material decision maps back to `Q-*` or `FACT-*` evidence; a permitted mechanical skip retains existing approval/evidence without inventing a ledger;
- every `ACCEPTED_OPEN` ledger question is allowed by the calling feature-spec policy, explicitly accepted by the user, and represented in the final feature artifact; a full ticket has none;
- question statuses, current understanding, candidate registers, open questions, and the next-question pointer agree; no unexplained `CANDIDATE`, `CONFLICT`, `AWAITING_ANSWER`, or stale pending marker remains in a ledger presented as complete;
- every factual statement is supported by user input or verified evidence;
- requirements, invariants, exclusions, and derived constraints are distinguishable; confirmed exclusions and preserved behavior hold across design, contracts/models, test cases, and any publication projection;
- no behavior, field, technology, dependency, path, contract, model, or test case was invented;
- material architecture and technology decisions include rationale, alternatives, consequences, and constraints;
- contracts and models are complete for the confirmed scope, respect caller needs and mapping/ownership boundaries from [shared artifacts](artifacts-and-traceability.md), and follow the calling skill's presence policy;
- every requirement maps to acceptance and every `TC-*` proves a confirmed requirement or preserved invariant at a meaningful verification seam, without introducing an unapproved optimization or behavior;
- relevant success, boundary, negative, failure/recovery, compatibility, concurrency, migration, security, accessibility, platform/runtime, and regression risks are covered or demonstrably not applicable, including material prohibited side effects;
- each additional check proves a distinct property; merge redundant checks or use the existing automated mechanism where it provides the same evidence, while retaining checks that cover different risks;
- every configured document language carries the same content: identifiers, field names, enum values, paths, numeric limits, examples, negation, optionality, units, and case outcomes match, and no language adds, drops, or shortens a requirement;
- artifact contents do not contradict each other or the verified baseline; when present, the publication projection preserves the complete self-contained implementation-relevant content rather than replacing it with a shortened or link-only summary;
- issued IDs remain stable, including gaps; new IDs do not collide with entries in their owning feature or workspace;
- the deliverable contains no raw grill transcript, stale placeholder, or hidden assumption;
- size and decomposition follow the calling skill's review and execution model;
- no external mutation or implementation permission is inferred from specification approval.

For feature specs, apply the readiness/revision rules in [artifacts-and-traceability.md](artifacts-and-traceability.md). A successful self-review yields `READY_FOR_APPROVAL`, not `SPEC_APPROVED`. Check actual user approval against the current revision before treating the latter state as valid.

After all applicable checks pass, keep the ledger `CONFIRMED` until the calling skill's required final specification or exact-content approval is recorded. Then mark it `MIGRATED` and archive it according to [requirements-grill-ledger.md](requirements-grill-ledger.md). Keep archived interview history out of publication projections and routine implementation context.

# Open Questions

Apply the calling skill's policy:

- a publication-ready full ticket permits no unresolved questions;
- a feature spec may retain a non-critical unknown only when the user explicitly accepts it and the unknown does not make an implementation step ambiguous;
- every critical unknown reopens the requirements gate.

# Verdict Handling

The calling skill defines the verdict names and visibility. Map the common outcomes as follows:

- ready: all applicable checks pass;
- revision required: the gap can be corrected without a new user decision;
- user decision required: a material ambiguity, contradiction, or scope decision remains.

For revision-required findings, correct only within confirmed scope and run the gate again. For user-decision-required findings, return to the shared grill and ask exactly one concrete question per turn.

Do not expose an internal-only checklist or verdict in a published ticket. Feature workflows may expose their spec-review verdict when their approval protocol requires it.
