# Backend and General Service Profile

Use for backend services, JVM services, workers, and general service-oriented features, together with the shared references in `spec-shell`. `ticket-spec` uses the analysis, grill, test-case, and artifact sections of this profile too; the planning and execution sections apply only to `spec`.

# Repository Analysis

Inspect only relevant:

- modules, packages, entry points, services, domain logic, repositories, and mappers;
- HTTP/RPC APIs, listeners, producers, scheduled jobs, callbacks, and queues;
- persistence schemas, migrations, transactions, locks, and queries;
- DTOs, serialization, validation, configuration, flags, and dependency wiring;
- external clients, authentication/authorization, retries, timeouts, and fallbacks;
- logs, metrics, traces, audit records, operational controls, and rollout mechanisms;
- unit, integration, contract, container, migration, and runtime verification prior art;
- the approved architecture workspace and Accepted ADRs covering the affected services, in the owning repository or the workspace's architecture repository, when they exist.

Build an impact map across behavior, contracts, models, ownership, compatibility, failure modes, observability, rollout, and verification surfaces.

An Accepted architecture ADR is baseline evidence. Link it from the requirement or decision it constrains; record a feature `ADR-*` only for a decision the architecture leaves open. A feature decision that contradicts an Accepted ADR goes to the grill as a material decision.

When a feature or ticket needs a new or revised API, event guarantee, or database design, use the relevant guidance of the `contract-and-schema-design` skill. When documenting an approved design, reuse its canonical entry in the form the feature or ticket requires. The calling skill owns the ledger, artifacts, and approvals.

# Grill Additions

Cover these branches when applicable:

- exact callers, entry points, business keys, and ownership boundaries;
- sync/async semantics, ordering, duplicate delivery, idempotency, and concurrency;
- transaction boundaries, partial completion, retry safety, and recovery;
- schema evolution, backfill, rollback, old/new producer-consumer compatibility;
- validation and error mapping across public and integration boundaries;
- authorization, sensitive data, auditability, operational limits, and failure visibility;
- rollout order, feature flags, mixed-version behavior, and dependency availability.

For multi-stage processing, distinguish admission, durable storage, business handling, and downstream effects. Define success and failure at the relevant stages; acceptance or acknowledgement is not automatically business completion.

Introducing shared infrastructure such as an inbox preserves existing business validation, skips, and fallbacks unless their change is explicitly agreed. Keep consumer-specific business rules with their owner; if reliability cannot be achieved without changing one, surface that concrete conflict through the grill.

Define terminal success by the required result actually being complete. A `completed` marker is not an intermediate duplicate-prevention lock; describe an intermediate/recoverable state only when the workflow needs one.

# Test-Case Additions

Consider relevant:

- endpoint, listener, job, callback, and application-use-case success behavior;
- invalid/missing inputs and authorization outcomes;
- dependency timeout/error, retry exhaustion, fallback, and recovery;
- duplicate, replay, ordering, locking, race, and idempotency behavior;
- transaction rollback and partial-side-effect behavior, including material crash gaps between an external effect, local persistence, and terminal status; define the observable result of restart or retry across those gaps;
- serialization and contract compatibility;
- migration on existing and empty data sets, rollback, and mixed application versions;
- persisted state, emitted events, logs, metrics, and audit evidence when they are acceptance contracts.

# Artifact Additions

**Contracts** may include API, event, callback, queue, external-client, authentication, and runtime-configuration semantics. **Data** may include domain entities, DTOs, persistence schemas, migrations, lock/idempotency records, and configuration models. A relational change uses the scope-wide database overview: one ERD of the change with its complete migration SQL below it.

Prefer a high-reach endpoint, consumer/handler, scheduled job, application use case, integration adapter, or persistence boundary as the verification seam. Use a pure domain unit only for an isolated rule.

# Planning and Execution

- A typical tracer bullet joins contract, migration, repository, client, service, listener, and tests as substeps of one delivery. `Database -> Repository -> Service -> Tests` is not a top-level plan.
- Cross-service, asynchronous, migration, security, and money-related changes often need more step boundaries because of actual risk, not because of their labels.
- Execution companions: `java-kotlin-development` for production Java/Kotlin code, `test` for authorized Java/Kotlin test changes, `code-review` for the step review; use the repository's equivalents for other stacks.
