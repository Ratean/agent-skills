# Storage and Database Schema Changes

## Fact and lifecycle

Determine who writes the fact, what changes it, and how long the reader needs it. Check where it is already stored or computed. A separate copy is justified by a concrete task, for example preserving the state as of a decision. Explain who creates the snapshot or updates the derived value, and when.

Group data by independent change and lifetime. An attachment version may live for years, while permission to upload it lasts a few minutes. When adding a state, show which action it allows, blocks, or resumes. To record progress, facts about completed steps are enough; add reservation and re-execution states only when a real executor acts on them.

Keep the history, versions, or audit of an entity's data with the aggregate that owns the data, in its own version or history table keyed by that entity, independent of the workflow that currently triggers the change. Link it to the triggering workflow only when that is explicitly required.

Persist only fields that have concrete readers. A system-wide correlation id that callbacks, recovery, or operators query stays a first-class indexed column; it may be null only for poison records whose identity cannot be extracted. Group non-indexed transport metadata, such as message keys and headers, in one small typed JSON column. A persisted marker that several components interpret is defined once in a narrow business contract that writers and readers reference. For immutable terminal rows, status plus `updated_at` is enough for retention; add dedicated terminal timestamps only for later mutations or explicit audit or SLA queries.

## Physical schema and reads

Choose table and column names by the [naming rules](../../java-kotlin-development/SKILL.md#naming): after the stored entity or fact. For a mutable table, derive keys, types, nullability, uniqueness, and relations from the write and read scenarios. Distinguish business identity, the technical primary key, and the identity of a repeated operation. State which relation the database enforces and which the application maintains. For flexible JSON, establish how old records are interpreted when the shape changes over time. Show the affected DDL in the project's dialect when the task requires a physical schema.

For an index, start from the actual query or an explicitly named planned query. Justify the column set and order through filtering, joins, sorting, and read volume. Compare with existing indexes and the write cost. If an execution plan is available, check the access path with it. Report expected speedup and measured results separately.

Any `LIMIT` over a source needs progress through a keyset cursor, a checkpoint, or a documented in-memory cursor; a plain ordered `LIMIT` can repeat the first page. Write the first page and the cursor page as separate queries instead of nullable predicates such as `:cursor IS NULL OR ...`, which PostgreSQL plans poorly. Keep the page size separate from the processing limit and stop reading when the remaining capacity reaches zero. Apply idempotency page by page and never materialize all payload rows or one unbounded group.

Stream a large source into bounded disk-backed storage grouped by a stable business key. Use readable keys, for example `{businessKey}_{paddedSequence}` decoded from the last delimiter, or length-prefixed ids, and deserialize payloads lazily one row at a time. Avoid speculative partitions, hashes, caches, and unexplained caps. Keep a provider's exact file name; when it encodes the business date, derive the date from the name, not from upload or modification metadata. Name derived values honestly, for example `provider_file_key`, not a provider id.

## Idempotency and concurrency

Derive business idempotency from the stable identity of the producer's operation, for example an aggregate id plus a decision id. Broker topic, partition, and offset identify a delivery, not the business event; keep them only for audit, diagnostics, or poison records. Enforce the canonical key with a database unique constraint. The first accepted payload is persisted; duplicates are no-ops unless a concrete action for a conflicting payload is approved.

Keep a shared inbox handler-neutral: the generic inbox lifecycle stays separate from handler-owned results, and each handler defines where its inbox obligation ends. When a durable workflow owns its own lifecycle, the inbox covers acceptance and successful handoff only; it does not reread workflow states, publish the workflow result, or become a second workflow engine. When one listener accepts several contract variants, every accepted variant reaches a handler or a working recovery path. An entry point that claims and routes by persisted metadata delegates variants with different completion, retry, or publication semantics to their own processors. Unsupported contracts stay terminal poison.

Prefer ordinary lookup, unique constraints, and scheduler or distributed locks. Add a pessimistic lock only for a proven row-update invariant, and never hold it around external I/O. When guarded SQL already protects the rows, do not add further locks. Use one fencing strategy for the row lifecycle: a truly monotonic generation, or compare-and-set on a high-precision lease expiry when attempt counts reset. Guard heartbeat and completion by id, processing status, and the expected fence, and document the protocol at its owner.

Batch recovery reserves execution capacity first, then claims and loads the recoverable rows with one bounded batch operation; a bounded candidate query followed by one claim and one load per row is not batching. Background recovery has its own in-flight limit and leaves a reserved share of the shared capacity to latency-sensitive immediate work, with immediate and recovery acquisition coordinated atomically. After persisting a result, keep the claim through the in-memory publish; on failure, return the row to scheduled pending so that recovery finds the result and skips business processing. Before restarting an intermediate state, distinguish a live claimed worker from an abandoned one and analyze the remaining crash window. Do not claim exactly-once external execution without downstream idempotency or durable reconciliation.

## Write, failure, and transition

If concurrent writes affect an invariant, name the conflicting pair of operations and the boundary where the invariant is enforced. Check how long a lock is held and when the external call happens. If the effect of an external operation survives a database rollback, trace the state and how processing continues after a failure.

For a new required column, a constraint, or a change of representation, take one existing record. Walk it through a read by the old version, a write during the transition, and a read after the switch, as far as these versions overlap in a release. For a required backfill, name the source of the value and the moment the constraint can be enabled. If the value for old rows is unknown, leave the choice of its semantics to the owner. How SQL is applied, and the recovery path on failure, follow the project's adopted process.

Before the first real deployment of an application, keep one initial target-state migration: fold design iterations into it instead of adding follow-up migrations, until the schema has a deployed compatibility boundary. Preserve approved DDL safety guards, such as `CREATE TABLE IF NOT EXISTS`, in both the specification and the migration, also when copying canonical DDL from an existing database; schema fidelity and rerun safety are separate requirements.
