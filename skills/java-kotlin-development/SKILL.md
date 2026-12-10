---
name: java-kotlin-development
description: 'Use this skill to write and modify Java and Kotlin backend code (JVM services, typically Spring Boot) following project rules for structure, DTOs, input validation, exceptions, imports, entities, contracts, persistence, integrations, configuration, scheduling, observability, and Spring/Lombok wiring. For Kotlin Multiplatform mobile code use `kotlin-multiplatform-development`.'
metadata:
  version: "1.0"
---

# Scope

Use this skill only for Java and Kotlin code-writing rules in existing projects. Project rules in `AGENTS.md` take precedence.

The rules target JVM backend services, mostly built with Spring Boot. A rule that names a library, such as Lombok, Jackson, Spring Data, or a scheduler lock, applies when the project uses that library; do not add the library only to satisfy the rule.

- Communicate with the user in the language of the conversation unless `AGENTS.md` sets one.
- Write all code and technical artifacts in English.

# Decision Escalation

- Stop before a risky change when current code contradicts the approved plan or spec, the root cause is uncertain, or a material technical choice affects behavior, contracts, persistence, transactions, external integrations, security, compatibility, or approved scope.
- Return `USER_DECISION_REQUIRED` with the exact context, code evidence, unresolved decision, viable options, recommended option when safe, and expected scope impact.
- Ask the user and wait for explicit approval before implementation continues.
- Do not escalate routine implementation choices already resolved by the approved plan, current spec, project rules, or existing code patterns.
- During implementation, consult the design skill only when those sources leave a material contract or storage choice open, such as how existing rows can supply a newly required field. Bring the affected scenario and proposed handling back to this decision process. [Contract and schema design](../contract-and-schema-design/SKILL.md).

# Coding Rules

## General

- Follow SOLID, DRY, and KISS.
- Do not treat existing code as a quality baseline.
- Prefer best practices for every new or modified code path, even if surrounding legacy code differs.
- No silent behavior changes.
- Preserve backward compatibility.
- Remove unused parameters and dependencies immediately after refactor unless the user explicitly asks to keep them.
- One class = one responsibility. Split at stable reasons to change, not at every method or lifecycle transition: do not add pass-through coordinators, publishers, classifiers, or wrappers that add no policy, and do not merge distinct responsibilities into one class to reduce the class count.
- One method = one action.
- Extract complex logic into named classes.
- Do not add result/outcome wrappers, internal ids, or extra return objects when callers only need a simple business decision.
- Keep runtime options that cross core boundaries in one command or override object. Remove obsolete defaulting overloads once every real caller passes the value explicitly.
- Use `LinkedHashMap` or another ordered collection only when order is a contract or the algorithm needs it.
- Keep enrichment linear: fetch and validate, extract a small value, apply it through focused helpers, save only on change, and log missing optional fields separately. Avoid mutable `updated` flags that mix these steps.

## Reuse and existing code

- Search for similar code to understand behavior, detect duplication, and find reusable helpers.
- Do not blindly copy existing implementations.
- Do not reuse or extend poor patterns just because they already exist.
- Reuse business behavior or contracts when needed, but implement the new code using current rules.
- If similar code is intentionally not reused because it is low quality, state that explicitly in the implementation plan.
- Backward compatibility does not justify introducing legacy patterns into new target-state code.
- Put new behavior next to a bloated legacy handler into focused collaborators instead of growing the handler.

## Flow separation and encapsulation

- When adding or changing a flow, identify what stays common and what changes independently. Implement each distinct business flow in its own cohesive class. If only one rule varies, extract that policy and reuse the common flow. Keep differences in values as data or configuration.
- Keep shared orchestration in the coordinating service and flow-specific decisions in the classes that own them. When selection is needed, select the implementation in one place and delegate instead of repeating variant checks throughout the workflow.
- Keep flow-specific recovery explicit in its own flow, not behind generic lifecycle flags in a shared router.
- Expose narrow operations that express what callers need to do. Keep mutable state and implementation details private. Enforce an object's invariants in the class that owns them so callers cannot bypass the rules or have to implement them again; validation of incoming request data follows the input validation rules below.
- A shared business rule, such as eligibility, takes the authoritative inputs (for example a product key) and owns their classification. Callers do not compute and pass policy booleans.
- Reuse or define a small common interface when implementations serve the same role and are interchangeable from the caller's perspective. Every implementation must honor the contract's guarantees for results, failures, and side effects.
- Put genuinely shared rules in cohesive functions or components. Compose policies that vary independently instead of creating a subclass for each combination.
- Use an abstract base class only when interchangeable implementations share a stable algorithm or common state with invariants. Enforce the shared guarantees in the base class and expose only the points that need to vary. Similar code alone does not justify inheritance.
- Keep changes to a flow-specific rule local to its owner. When extending legacy code, apply this separation within the approved scope and preserve the behavior of unaffected flows.

## Naming

- Choose names from verified domain language and actual behavior. Keep ticket ids, product, variant, or initiative labels, rollout terminology, and temporal labels such as `new`, `old`, or `current` out of identifiers unless they name a real domain concept. Follow explicit repository conventions; inspect existing code for behavior and compatibility, not as a naming template.
- Name a class or interface after the concept it represents, the operation it performs, or the policy it owns. Add a qualifier only when it distinguishes a real responsibility, scope, or variant.
- Search for an existing type before adding one. A concept that several flows can share (outcome, channel, product code) gets its concept name and lives in the domain model, even when only one flow uses it today. Agreed wire values keep their spelling; only code identifiers lose the label.
- Name a reusable technical component, such as a listener factory or client configuration, after its transport and acknowledgement contract, not after its first consumer.
- Name packages and folders after a stable domain capability or responsibility. Each path segment should narrow what belongs there. Avoid generic buckets and words that merely repeat the parent path.
- Name methods after the action they perform or the result they return. Make material side effects visible in the name.
- Name variables, parameters, and fields after what the value means at the point of use. Distinguish state, source, or units when they matter. Name booleans as predicates and collections after their contents.
- Name tables after the entities, relationships, or facts they store. Name columns after the stored values. The workflow that introduced a table does not determine its name.
- Names introduced by earlier commits of the same task belong to the task: check them before adding code beside them. After a naming correction, fix every occurrence of the same label across packages, classes, routes, adapters, resources, configuration keys, environment variables, columns, and tests; agree database names with the user.
- Keep existing public and persisted names compatible. Rename them only within approved scope and account for affected callers and migrations.

## Layer boundaries

- Layout comes from, in order: the existing project's own structure, then the layout named by `structure.backend` in the [configuration](../spec-shell/configuration.md), then the principles below. Do not reorganize an existing project to match a configured layout without approved scope.
- Separate these kinds of code, whatever the folders are called: shared business concepts (the domain), use cases and business decisions per feature (the business core), inbound adapters (HTTP controllers, message listeners, schedulers), and outbound adapters (database, HTTP clients, message publishers), plus cross-cutting technical infrastructure. Dependencies point inward: adapters depend on the core, the core depends on the domain, the domain depends on nothing technical.
- Group a business area into cohesive feature slices inside these kinds instead of adding a new top-level package per business domain.
- Keep controllers thin: validate and map the HTTP contract, adapt transport objects to neutral inputs, and invoke the use case. Pass an `InputStream`, `Reader`, or typed value into core instead of `MultipartFile` or another transport type. Feature-specific parsing belongs to the feature slice, not to the controller or a generic HTTP package.
- Keep protocol, transport, controller, HTTP, serialization, and data-format concerns out of service, core, and domain code.
- Map service/domain/business exceptions to HTTP status codes only at controller, advice, or adapter boundaries.
- Domain code must not depend on Spring wiring, configuration classes, or transport DTOs.
- Put feature-specific properties and wiring in the nearest cohesive feature or core package, not in generic top-level `config` packages.
- Place new business decisions that orchestrate outbound adapters in the feature's business-core slice or the nearest approved application slice. Use legacy catch-all service packages only when modifying that legacy flow in place.
- Wire details of an integration event belong to its messaging adapter: the topic comes from configuration, and the event type is an adapter-owned enum. Core asks the adapter to publish a typed command. A hardcoded topic or event-type string in existing code is not a baseline; when a change touches such a publish call, move them into the adapter in the same change or flag it in the plan.
- Outbound HTTP adapters, their DTOs, and configuration stay with the outbound adapters; catalog and business lookup rules stay in the business core or domain. Add a core port only for a real new adapter or an approved abstraction. When an approved legacy connection owns the transport and replacing it is out of scope, keep use-case enrichment beside core instead of wrapping it in a new adapter.
- Keep application processing limits out of generic integration lookup contracts. When reaching a cap must stop further external calls, the core selector owns the iteration and the remaining capacity.
- Keep a production package or folder at 7 direct classes or fewer, unless the configured layout sets another limit. When new classes would take it past 7, place them in a cohesive subpackage by responsibility, feature, contract type, or integration boundary. Moving existing classes needs approved scope.
- A portable or core fix depends only on the collaborators its invariant requires. Optional integrations and their tests stay out of it.

## Variables

- In Java, prefer `var` for new or modified local variable declarations unless explicit type improves readability, disambiguates overloads, or is required by an API.
- Do not rewrite untouched local declarations only to introduce `var`.
- In Kotlin, prefer `val` by default. Use `var` only when mutability is required.
- Do not create a variable only for return.

## Exceptions

- Do not throw and catch the same exception in one flow; use a return value or a narrower method instead. The only exception is a real boundary, such as translating a library failure at an adapter edge.
- Do not swallow errors.
- Service layer must throw narrow service or domain exceptions, not protocol, transport, or data-format exceptions.
- Private technical invariant failures may use standard runtime exceptions such as `IllegalArgumentException`, `NoSuchElementException`, or `IllegalStateException`.
- Error messages must name the failed business condition and include a relevant non-sensitive value when it helps diagnosis.
- Do not add broad global handlers that convert every `IllegalArgumentException` into a public HTTP 400. A public failure gets one narrow exception and one handler.
- In a best-effort step whose failure must not stop the main flow, keep two catches with the same fallback: first the integration exception (for example `RestClientException`), logged as that integration's failure with its message; then `Exception`, logged as unexpected with its type, message, and stack trace. Catching only the integration exception lets programming errors abort the main flow.

## DTO

- Never use `JsonObject`, `ObjectNode` or `JsonNode` as a DTO. A JSON tree is allowed only for an opaque value that the service stores and relays without interpreting it, such as OCR fields passed through to another service.
- Always use explicit DTO types.
- In Java, use `record` + `@Builder` for DTOs, including nested response, error, and outbound request records, and build them with named builder calls. Set optional parts conditionally on the builder instead of passing a ternary with `null` to a positional constructor.
- In Kotlin, use `data class` for DTOs.
- Do not add `DTO` or `Dto` suffix to DTO names.
- Group related DTOs by operation or contract, next to the target class that uses them: in the same package when nesting is not used, never in generic `dto` or `models` packages.
- Keep request, response, and nested payload DTOs together in one local group, for example one interface with nested types or one parent type with nested DTOs.
- Use builders for result records with several fields, especially several same-type fields where positional constructors are easy to confuse.
- Do not add production constructors only for tests; expose a production-acceptable builder, constructor, factory, or deserialize a fixture.

## Input validation

- Validate the shape of a request on its DTO with Bean Validation: `@Valid` on the `@RequestBody` or message payload, `@NotNull`, `@NotBlank`, `@Size`, `@Pattern`, and element constraints such as `List<@NotNull @Valid Item>`. Size a text field to the column that stores it; for example, a MySQL utf8mb4 `TEXT` column takes at most 16,383 characters.
- Bind typed request records with standard Jackson binding instead of custom deserializers. Check exact integers before conversion, and bound decimal magnitude and scale before hashing or formatting.
- Handle `MethodArgumentNotValidException` at the controller or its advice and answer in the endpoint's existing error format, naming the field.
- Put the rules annotations cannot express (rules that depend on another field, the operation type or stored data) in one validator class per operation, called once before the business logic. The business and persistence code receives valid input and does not check it again.
- Before adding a check, find where the operation already validates and extend that place. Preserve the existing error precedence: a new guard runs after the existing validation unless a changed order is approved.
- Test shape rules in controller tests and data-dependent rules through the validator.

## Contracts, events, and lifecycle

- Represent closed contract values with existing domain enums instead of strings or local constants.
- An enum owns the parsing of its wire or text value through a static `from(String)` (in Kotlin, a companion `from`). Annotate it with `@JsonCreator` when the enum belongs to an adapter; domain and core enums keep a plain `from` without Jackson annotations. For an open contract, `from` returns an explicit `UNKNOWN` constant; when an unknown value must be rejected, it returns `Optional`. A wire value that differs from the constant name, or a mapping to another enum, is a field of the enum. Bind typed fields such as `UUID` and enums through Jackson so callers receive typed values. Lookup tables, `values()` scans and `valueOf` inside `try` live only inside that `from`.
- Keep contract and nested type names concise and aligned with approved business language.
- Preserve monetary precision from input through mapping and storage. Parse decimal text directly to an exact decimal type and round at the step defined by the business rule.
- Parse each payload once per processing branch; pass typed contracts or typed context to mappers.
- Do not pass routing DTOs or adapter-only routing artifacts into business mappers.
- New code does not call `ObjectMapper` or any other JSON library directly. Spring MVC and messaging converters serialize typed request and response records; Hibernate maps JSON columns to typed values with `@JdbcTypeCode(SqlTypes.JSON)`; shared platform components (outbox, inbox, HTTP clients) own payload serialization behind typed APIs. Model dynamic keys with `@JsonAnyGetter`/`@JsonAnySetter` or `@JsonUnwrapped` instead of building `ObjectNode` by hand. If a platform API accepts only a raw string, extend it with a typed variant instead of serializing in each feature.
- A direct `ObjectMapper` call is allowed only inside such a shared platform component, or when modifying legacy code that already uses one. In legacy code prefer Jackson over Gson.
- On Spring Boot 4, use the Jackson 3 types from `tools.jackson.*`. Use `com.fasterxml.jackson.*` only when the project explicitly depends on and configures Jackson 2; do not add a manual mapper bean to satisfy autowiring.
- Keep event-specific discriminator decisions at the adapter or handler that owns the discriminator.
- Route by the header that owns routing. Handle a message without legacy headers under the existing legacy contract, not as a new-domain event. When the producer's event type is authoritative, select by it without extra payload-field gates.
- Add a contract field only when the consumer cannot restore the data from an existing id and its authoritative source.
- For a new HTTP route, return what the caller actually uses in an operation-specific success DTO. Reproduce a legacy response format only where an existing caller depends on it.
- Name a persisted field `link` or `url` only when it stores a caller-usable URL; build it with the SDK's URL utilities from the configured region or endpoint, and keep bucket and key separately for durable lookup. An internal storage URI gets a name that says so, unless the contract explicitly asks for that shape.
- Normalize lifecycle state at the correct boundary before shared processing.
- Determine outcome, persist status, then log or run follow-up hooks.
- Method and helper names must match actual side effects. Do not call a communication-only helper from a path that must silently change state.

## Imports

- In production code, do not use static imports for constants.
- In production code, do not use static imports for methods.
- Do not use fully qualified class names in code such as `java.util.List.of()`.
- Use regular imports instead.
- The one exception: when a nested type is named `Exception`, write `Owner.Exception`, and `java.lang.Exception` where both meanings occur.

## Comments

- Do not add comments to classes, methods, fields, records or code lines by default.
- Never reference specifications, tickets, decisions, test cases or contracts (for example `PROJ-123`, `Q-*`, `TC-*`, or a contract number) in code comments.
- Do not restate what names, types or obvious code already say.
- Add a comment only when the user explicitly asks for it, when the code is genuinely hard to understand, or when it must explain why the code must not be changed in an apparently simpler way.

## Logging

- Always use `SLF4J` for logging.
- Diagnostic logging must answer the immediate question with the smallest targeted log.
- Do not add method-wide tracing when one or two focused logs near the branch/result are enough.
- Never log full payloads. Log bounded non-sensitive values, source/path, fallback value, and reason when useful.
- Do not add request, client, or correlation ids to business method signatures only for logging. Reuse the service's established MDC keys, set job context once at the execution boundary, and log technical diagnostics at their owner.
- Propagate MDC across custom executors, virtual threads, and async callbacks with the project's existing task decorator or executor wrapper. Without one, capture the MDC map before submission, set it in the child task, and restore the child's previous map in `finally`. When the boundary shares an HTTP thread, remove only the keys you own.

## External calls

- Do not make duplicate API calls in one flow.
- Reuse previously fetched data.
- When a large outbound request is assembled from several external sources, load every input once per execution into one typed context first. Builders and mappers only assemble that context and make no external calls; a reused component that fetches internally accepts already-loaded data instead. Test that each external source is called once.
- Keep HTTP calls, message publishing, and other external I/O outside any active transaction, including anywhere in the call stack of a `@Transactional` method.
- When a project HTTP client is the reference for a new one, inspect its base classes, configuration, properties, call sites, and dependency versions, and check every outbound client the change introduces. Surface an incompatible API before implementing, and keep the approved abstractions with the transport the user selects.
- Extend shared HTTP/RestClient configuration instead of duplicating pool, timeout, request-factory, or default-header setup. Resolve a new endpoint through the integration's configured endpoint enum or property map, not a new inline path literal.
- For known response shapes, deserialize to typed DTOs with the client API instead of fetching `String` and manually parsing. Put a one-to-one conversion from a response DTO to a core type on the response DTO.
- Model a documented external endpoint as a reusable typed client operation, not as a projection limited to the first current consumer unless the user explicitly approves that scope.
- Keep integration clients cohesive by external/domain responsibility. Do not add unrelated endpoint methods to a generic catch-all client when a domain-specific client boundary exists.
- Before naming an outbound integration, verify the downstream service in the caller's endpoint configuration and the deployment manifests. Name the package and configuration after that service and the client after its resource or operation; preserve deployed configuration keys during a rename.
- Keep cache-first or fallback policy, transport error classification, and fallback diagnostics in the integration service that owns the resource; downstream mappers consume its best-effort result. Cache refresh and eviction stay with the owning client configuration.
- Do not add pass-through service/facade methods that only delegate to a lower-level client and add no policy, orchestration, error translation, caching, or contract value.
- When replacing a legacy client boundary, deprecate it as a whole with replacement guidance and implement only the replacement operations needed now.
- Apply object-storage retention through the existing upload tag or marker contract on the put request. Tags delete nothing without a matching bucket lifecycle rule; verify who owns that rule before changing it.

## Database access

- Do not perform database calls in a loop over a batch of items.
- Do not load a batch and then execute one database query per batch item.
- Build database reads and writes in batches instead of per-element calls.
- Avoid N+1-style database access patterns.
- Give each table its own repository (an entity with a Spring Data repository, or a JDBC repository) in its persistence slice. Do not add queries for another table to an existing repository because it shares a transaction manager; a read query that only joins another table stays with the table it returns.
- Keep the target project's persistence stack when porting code, for example adapt JPA patterns to Spring Data JDBC.
- Prefer ordinary lookup plus database uniqueness or scheduler/distributed locks. Add pessimistic locks only for a proven row-update invariant and never around external I/O or long-running work.
- SQL `LIMIT` over a source must pair with progress: keyset cursor, checkpoint, or documented in-memory cursor. Plain ordered `LIMIT` can repeat the first page.
- Keep source page size separate from processing limit and stop reading when remaining processing capacity reaches zero.
- Use the existing JDBC and transaction timeout policy. Add a local statement or transaction timeout only for an approved operational deadline, and do not set the same limit twice when Spring already applies the transaction's remaining time to statements. Bound a batch by row count and commit scope; a timeout is not fencing.
- Use the project `Clock` for new persisted timing fields instead of `LocalDateTime.now()` or JVM default timezone.
- Entities, projections and query parameters carry a status, type or code as its enum: `@Enumerated(EnumType.STRING)` on entity fields, enum return types on interface projections and scalar queries, and enum parameters bound in native SQL through SpEL such as `:#{#status.name()}`. A value from an open external set is normalized to its enum, with `UNKNOWN`, before it is written, so every read returns the enum. A plain string stays only for a value that has no enum, such as a legacy slug.
- Keep production diagnostic SQL and troubleshooting code read-only: plain `SELECT`s. Mutations, DDL, temp objects, session state, and helper objects need explicit permission.
- For keys, idempotency, locking, paging, and migrations, apply the [storage guidance](../contract-and-schema-design/references/storage.md) when the choice is not already settled.

## Database entities

- Entities must be `class`, not `record`.
- In Kotlin, entities must also be regular `class`, not `data class`.
- Place entities near the repository.
- In Java, use Lombok `@Getter` and `@Setter` only; do not use `@Data`. Kotlin entities declare their properties directly.
- Prefer a shared abstract base entity for common fields used by all entities.
- Put `id` into that base entity when the model allows it.
- Keep `equals` and `hashCode` implementation by `id` in that base entity when a single-id pattern is used.

`equals` and `hashCode`:
- by `id` only,
- for composite id: all id fields,
- if there is no id or a common base entity does not fit: ask the user before deciding.

## Configuration

- Bind every value the business or operations may tune — ratios, thresholds, amount and tier boundaries, required periods, concurrency and batch limits, lock leases — through a validated feature-local `@ConfigurationProperties` record, with the current value as the `application.yml` default. Keep `static final` for values that change only together with code: wire and contract identifiers, external system identifiers, schema versions, column limits, and rules of the algorithm itself.
- Check annotation attributes as well as fields and method bodies: replace a tunable literal, such as a scheduler-lock lease, with a placeholder bound to the same properties, and verify that the Spring proxy sees an override.
- Group the settings a component reads into one feature-local properties type injected through the constructor instead of separate `@Value` fields. Keep annotation placeholders where Spring consumes them.
- Preserve existing environment variable contracts, configuration keys, and defaults unless a migration is approved.
- A `${ENV:default}` placeholder requires the variable only when the default is empty. Use non-secret dummy values for local defaults.
- Config-driven sentinels must be explicit at the boundary, for example when `0` means unlimited or disabled.
- The service carries only production code and configuration. Do not add options, branches, or fixtures that exist only for a local stack; make the local stack imitate production instead, for example through SDK-standard variables such as `AWS_ENDPOINT_URL_S3`.
- Keep machine-specific toolchain workarounds, such as a Docker API pin for Testcontainers, out of repository configuration. Pass them to the one command that needs them, make sure they reach the forked test JVM, and report the result as local evidence.

## Scheduling

- Use the project's existing scheduling mechanism, for example `@Scheduled` with `@SchedulerLock` where single ownership matters, with interval and on/off from properties and one bean per independently switchable job. Do not build a custom lifecycle loop, executor, or thread pool to avoid a side effect of the shared mechanism; name that trade-off to the user instead.
- A manual trigger calls the same top-level use case as the scheduler.
- Keep distributed lock names stable across instances.
- Decide whether a distributed job lock protects data or only avoids duplicate work. When guarded SQL such as `FOR UPDATE SKIP LOCKED` already protects the rows, keep the plain scheduler-lock annotation: no custom lock executor, lease renewal, or callback to approximate strict ownership. Document lease-expiry overlap separately from row safety.

## Observability and metrics

- When adding or changing a metric, design what it measures, its name, labels, and time boundaries with the [metrics guidance](../contract-and-schema-design/references/metrics.md).
- Business services should not assemble metric-only labels. Derive metric tags inside observability collaborators from existing domain context.
- Recorders receive existing domain context or already-derived bounded labels; they do not reparse business payloads. Keep one normalization point per label and one dedupe gate for sibling metrics of the same event.
- Before adding a recorder to a metric service that already owns several metric families, extract the new one into a cohesive collaborator.
- Keep observability code in the project's observability package (with the cross-cutting infrastructure) or its cohesive concern-based subpackages, even when it reads domain objects.

## Spring and Lombok

- Use Lombok `@RequiredArgsConstructor` instead of manual constructors that only assign final fields.
- When Lombok constructor injection uses custom qualifier annotations, ensure `lombok.config` copies those qualifiers to generated constructor parameters.
- After adding constructor dependencies, update the tests that instantiate or load the class with the minimal mocks or beans of the local pattern. This is part of the production change, not a separate test scope.
- Fix a circular bean dependency by changing the dependency direction: split the responsibility that closes the loop, or communicate through an after-commit event. Do not break it with `@Lazy`, lazy collections, or `ObjectProvider` indirection.
- Stateless helpers with no dependencies or state should be final static utilities with private constructors, not Spring beans.

# Implementation Discipline

- Detect root cause before fixing.
- Evaluate impact before changing code.
- Avoid partial fixes.
- Keep a fix inside the confirmed flow, stage, endpoint, topic, and contract. Incidental hardening, logging, security, replay, rollback design, rollout controls, feature flags, and legacy cleanup are follow-up work unless risk, `AGENTS.md`, or the user requires them.
- Fix a protocol mismatch at its boundary, for example a topic-scoped `ErrorHandlingDeserializer` for one topic's deserialization failure instead of changing working DTOs, processors, or the global retry policy.
- Reuse one retry counter and backoff policy across processing and recovery unless separate policies are approved.
- Verify an exact JDK or library signature against the configured JDK or resolved dependency before replacing an API. Run compilation without hiding its exit status and report only actual results.
- Before planning a sync or cherry-pick, inspect the named source ref directly and prove ancestry with Git; a comparison against another branch proves nothing about the source.
- When runtime behavior contradicts a local change, establish what is deployed before drawing conclusions; see [investigation](../investigation/SKILL.md).
- If unexpected unrelated changes are detected, stop and ask the user.
