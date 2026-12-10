# Shared Specification Artifacts and Traceability

Use these rules whenever a feature or ticket specification records requirements, contracts, models, test cases, or verification evidence. The calling skill owns filenames and whether an artifact is mandatory or conditional.

# Requirement Model

Use stable identifiers within one workspace:

- `REQ-*` for functional requirements;
- `REQ-NF-*` for non-functional requirements;
- `INV-*` for preserved behavior and invariants;
- `ADR-*` for material architecture or technology decisions;
- `API-*`, `EVT-*`, `INT-*`, and `CFG-*` for contract entries;
- `DM-*`, `DB-*`, and `STATE-*` for model and state entries;
- `TC-*` for behavioral test cases;
- `AC-*` for acceptance criteria.

The working ledger also uses `Q-*` for material interview decisions and `FACT-*` for verified baseline evidence. A feature's convergence check uses `CF-*` for its findings. These IDs may appear in source/evidence fields but never replace final requirement, decision, contract, model, test-case, or acceptance IDs.

Every distinct contract, model, or state entry must carry its identifier in the heading or table row where the entry is defined, for example `### API-01. POST /orders` or `### DM-01. Order`. A section heading such as `API` or `Domain models` groups entries but does not define an identified entry by itself. Use only applicable families; do not create placeholder entries to exhaust the list.

Issued IDs are immutable: never renumber retained entries or reuse removed, rejected, or superseded IDs. Gaps are valid; allocate new IDs after the highest issued number in that family. Template examples do not issue IDs. Carry an existing feature entry's ID into its active delta; allocate new feature IDs against the root and other active/archived changes so merging cannot collide. Find the highest issued IDs with a targeted identifier search rather than loading complete archives. Separately owned tickets and Epic children keep their own sequences; qualify cross-workspace references with the owning path.

Each requirement must be atomic, unambiguous, and attributable to user confirmation or repository evidence. Keep derived constraints distinguishable from user-owned requirements. Never turn an assumption or unresolved question into a requirement.

# Architecture Decisions

Record a decision as `ADR-*` when it materially constrains implementation, compatibility, dependencies, rollout, cost, ownership, or future changes. Include:

- selected option;
- rationale and evidence;
- alternatives considered;
- why alternatives were rejected;
- consequences and constraints.

Do not create ADR entries for local mechanical choices that can be derived during implementation without changing the approved result.

# Contract Content

For every applicable API, event, callback, queue, external integration, or public runtime/configuration contract, capture:

- owner, callers, producer, or consumers;
- trigger, route, method, topic, or channel;
- authentication and authorization;
- request, response, payload, headers, fields, types, nullability, and defaults;
- validation, success, and error semantics;
- timeout, cancellation, retry, idempotency, ordering, duplicate, and recovery behavior;
- compatibility, versioning, rollout, and observability constraints.

Derive public fields from the caller's approved workflow, not simply from available storage columns. If a required field is unavailable in the current data flow, resolve its source and mapping rather than omitting it because it is absent from storage. For example, a document list may need the uploaded `fileName` but have no caller need for `updatedAt`.

For cross-service decisions, identify the final decision authority and the execution or transformation responsibilities of downstream participants. Distinguish business identity, idempotency keys, and correlation identifiers when their semantics differ; document their purposes in the existing contract entries.

Describe only verified current behavior and confirmed deltas. The calling skill decides whether absence is represented by an omitted file or by an explicit no-change statement.

# Data and State Model Content

For every applicable domain, DTO, serialization, persistence, cache, file, configuration, client-state, or platform-state change, capture:

- owner and source of truth;
- fields, types, nullability, defaults, validation, and invariants;
- lifecycle and state transitions;
- serialization and mapping boundaries;
- schema, constraints, indexes, read/write ownership, and transaction expectations;
- migration, backfill, rollback, retention, invalidation, and compatibility;
- concurrency, offline, synchronization, and conflict behavior when applicable.

Treat parser/input DTOs, domain models, persistence, and public responses as separate boundaries. Retain a field at each boundary only for a confirmed purpose or an evidence-backed invariant; parser output alone does not require a database column or public field. Record meaningful mapping and storage/lifecycle reasons in the existing model entries without adding a mandatory per-field justification table.

Do not invent a model to fill a template. The calling skill decides whether an unaffected model is represented by an omitted file or an explicit no-change statement.

## HTML Database Overview

In `spec.html` and full `ticket.html`, a relational schema change or SQL migration requires one primary **Data** tab for the entire document scope, even when features, components, or steps have their own tabs.

1. Start with one interactive ERD of the **change**: the tables, fields, and relationships the scope adds, modifies, or removes. Mark each one with its `state` (`new`, `changed`, `removed`) so the change reads at a glance. Add an unchanged table only as the anchor of a changed relationship, and show only its fields that relationship needs; the diagram fades it as context. Leave out every other table the scope merely reads or writes rows into. Group by actual database or schema; do not depict cross-database references as foreign keys unless they are enforced as such.
2. Put one complete, ordered migration SQL block immediately below the ERD when SQL is required. Include all in-scope statements, including required backfills, in execution order. Preserve real migration boundaries and transactions; when statements cannot run as one script across targets or runners, label the executable segments by target and order within the same SQL section. This is a consolidated review view, not a requirement to merge repository migration files.
3. Keep partial ERDs when useful as detail views. Link them and any affected steps to the overview, and to the relevant part of the common SQL when applicable. Do not scatter separate copies of migration SQL across tabs. Omit ERD and SQL placeholders when inapplicable.

Before marking ready, reconcile the overview with the confirmed database impact and the complete migration. Every added, changed, or removed table, field, and relationship must be visible and marked in the overview, and every required SQL statement must be reviewable below it. The ERD and SQL must describe the same outcome. Fail review if coverage exists only across separate tabs or the SQL is only a sample.

# Verification Seams

Choose the fewest stable seams that prove the approved observable behavior:

1. externally observable route, API, event, screen, or workflow;
2. consumer, handler, scheduled job, navigation flow, or application use case;
3. integration or platform adapter when that boundary is the contract;
4. persistence or serialization boundary when storage or wire behavior is the contract;
5. pure domain unit only when the rule is genuinely isolated there.

Prefer existing repository test and evidence patterns. Add a new seam only when no existing boundary can prove the behavior without coupling verification to implementation details.

For each seam record observable behavior, mapped `TC-*` IDs, applicable platform/runtime coverage, existing or new status, repository prior art, expected evidence, and expected test location when automation is required.

# Traceability

Maintain a compact mapping from source to acceptance:

| Requirement / invariant | Source and evidence | Architecture decision | Contract / model | Test cases / evidence | Acceptance criterion |
| --- | --- | --- | --- | --- | --- |
| REQ-01 | <Confirmed or repository-derived source> | ADR-01 / - | API-01 / DM-01 / - | TC-01 / other approved evidence / - | AC-01 |

Rules:

- Every confirmed decision maps to at least one requirement, invariant, architecture decision, contract, model rule, dependency, or acceptance criterion.
- Every requirement and invariant maps to an acceptance criterion.
- Every `TC-*` maps to the requirement or invariant it proves and to a verification seam.
- Contract and model entries map back to the requirement that needs them.
- Feature implementation steps map to the relevant requirements and test cases; ticket specifications omit step mapping.
- A missing mapping is either a real specification gap or an explicitly justified non-applicable relation.

# Synchronization

Keep the overview, specialized sections or artifacts, traceability, implementation steps, and any publication projection semantically aligned. When an approved change affects behavior, contract, model, architecture, or acceptance, update every affected representation in the same specification revision.

# Feature Readiness and User Approval

Feature workflows distinguish self-review readiness from user consent:

- `READY_FOR_APPROVAL`: the current artifact revision passed self-review; it is not user approval.
- `SPEC_APPROVED`: the user explicitly approved that exact reviewed revision. Requirements-grill confirmation is a separate earlier gate.
- `REVISION_REQUIRED` and `USER_DECISION_REQUIRED`: unresolved review or decision work; neither authorizes implementation.

Keep a compact approval section in the calling skill's authoritative feature/change artifact: current revision (for example `r1`), state, self-review result/date, and user approval evidence with the approved revision and the actual message reference or date plus faithful wording. Steps refer to this approval rather than inventing their own consent. Do not request an already recorded approval again when the revision and scope are unchanged.

A change to the approved target semantics or plan in any covered artifact, including contracts and cases, increments the workspace revision and invalidates the affected approval. Preserve the old evidence as historical, not current authorization. Pure formatting, repaired paths, and execution-progress updates do not require a new revision. Synchronizing root current-state files with an already approved and implemented delta does not propose new target semantics: record the source change and its approval, without requesting duplicate consent or claiming a new user confirmation. If grilling reopens, record invalidation in the active ledger immediately and update artifact status only after that gate passes. Always inspect an active ledger before relying on old artifact approval.

Ticket workflows retain their separate internal readiness and exact-publication-content approval states; they do not use `SPEC_APPROVED`.
