---
name: code-review
description: 'Use this skill to review Java and Kotlin backend code changes following project rules for findings, regressions, readability, dead code, transactionality, code reuse, Definition of Done validation, class size, package/folder class count, OOP and SOLID, tests, contracts, persistence, integrations, and observability. A review the user asks for is delivered as an HTML report. For Kotlin Multiplatform mobile changes use `mobile-code-review`.'
metadata:
  version: "1.0"
---

# Scope

Use this skill only for code review and pull request review in existing Java and Kotlin projects. Project rules in `AGENTS.md` take precedence.

- Communicate with the user in the language of the conversation unless `AGENTS.md` sets one.
- Write all code and technical artifacts in English.

# Review Rules

- Leave the reviewed code as it is. Any required fixes must return to the approved implementation workflow before the review is repeated. The report files of a review the user asked for are the only files a review writes.
- Perform the mandatory post-implementation review after implementation with the approved scope, resulting diff, and validation results.

## General

1. Inspect the changed code and identify the behavioral surface.
2. If the review includes Java or Kotlin production code, load and apply [../java-kotlin-development/SKILL.md](../java-kotlin-development/SKILL.md).
3. If the review includes Java or Kotlin tests, load and apply [../test/SKILL.md](../test/SKILL.md).
4. Run the `Mechanical Checks` below over the diff before the judgment-based review.
5. Look for correctness issues, regressions, missing tests, maintainability problems, and architecture violations.
6. Always perform an explicit dead-code check: highlight unused classes, methods, fields, and local variables and require their removal unless the user explicitly asks to keep them.
7. Always perform the transactionality check in `Transactions` below.
8. Always analyze behavior reuse. For production Java/Kotlin changes, also perform the mandatory cross-class review in `OOP and Model Consistency` below; inspecting each changed class in isolation is insufficient.
9. For every changed production Java/Kotlin package or folder, count direct sibling production classes and apply the package-size rule in `Design` below.
10. If a specification exists and it contains `Definition of Done`, always verify whether each DoD condition is actually satisfied by the implemented code and tests.
11. Report only actionable findings. If there are no findings, say that explicitly and mention residual risks or testing gaps.

- Present findings first.
- Keep summaries brief and secondary.

## Finding Threshold

- A finding connects changed code to an approved invariant and a concrete impact. The invariant comes from the spec, the user, `AGENTS.md`, the rules this skill loads, or a verifiable obligation of an existing consumer.
- Do not report as defects: work the user deferred, unchanged generic infrastructure the diff only uses, validation the requirements do not ask for, or missing database triggers, immutability guards, and other defense-in-depth that the spec does not require and that no application path bypasses. Mention such a gap at most under `Residual Risks`.
- When the change is one step of a larger feature, check whether the spec leaves a concern, such as endpoint authentication, to a later step before reporting it. If it does, or the scope is unclear, record it as a residual risk and ask; do not recommend changing the caller contract.

## Mechanical Checks

Search the added production lines of the diff for every pattern below and resolve each hit against its rule in `java-kotlin-development`. Compliant neighboring code proves nothing about a new line: the check is complete when every hit is either compliant or reported.

| Search for | Rule to verify |
| --- | --- |
| `record ` declarations | A Java DTO or multi-field result record carries `@Builder` |
| `new <Name>(` for every record the diff declares or constructs | DTO records are built with named builder calls, not positional arguments |
| `import static` | Production code uses regular imports |
| Fully qualified names outside the import block, such as `java.util.List.of()` | Regular imports instead |
| `ObjectMapper`, `readValue(`, `writeValueAsString(`, `ObjectNode`, `JsonNode`, `JsonObject`, `Gson` in new feature code | Typed DTOs; serialization owned by Spring MVC, Hibernate or a shared platform component, as `java-kotlin-development` requires |
| `@Data` | Entities use `@Getter` and `@Setter` only |
| Type names ending in `Dto` or `DTO` | DTO names carry no such suffix |
| `.now()` without a `Clock` argument | New persisted timing fields use the project `Clock` |
| `@Transactional` | Follow the annotated method's call stack for external I/O under `Transactions` |
| `values()` scans, `Map<String, …>` lookups to enums, `valueOf(` inside `try`, and string constants for event types or statuses outside an enum | The enum owns parsing through `from`, with `@JsonCreator` on adapter enums and `UNKNOWN` or `Optional` as `java-kotlin-development` requires |
| `String` entity fields, projection getters and repository parameters that hold a status, type or code; `valueOf(` and `.name()` around repository calls | Entities, projections and query parameters use the enum type as `java-kotlin-development` requires |
| `static final` numeric, `BigDecimal`, `Duration` or `Period` literals, and inline numeric literals in business conditions | A value the business or operations may tune is a validated property; constants hold only identifiers, versions, schema limits and algorithm rules, as `java-kotlin-development` requires |
| `@RequestBody` without `@Valid`; null, blank, length or format checks on request fields in controllers, services or core | Request shape is validated by DTO annotations and the remaining rules by one validator per operation, as `java-kotlin-development` requires |
| `@Value` fields, and literals in annotation attributes such as lock durations | Settings of one component are grouped in one properties type; tunable annotation values are placeholders |
| `//` and `/**` in added lines | Comments meet the narrow exceptions of `java-kotlin-development` and reference no tickets, specs or decisions |
| `@Lazy`, `ObjectProvider` | A bean cycle is fixed by dependency direction |
| `SmartLifecycle`, `Executors.`, `new Thread`, scheduled executors for periodic work | Background jobs use the project's scheduling mechanism |
| Topic literals and event-type strings in core, `com.fasterxml.jackson` imports on Spring Boot 4 | Wire details live in the messaging adapter with the topic from configuration; Jackson 3 types on Spring Boot 4 |
| `LinkedHashMap` | Order is a contract or required by the algorithm |

## Correctness

- Broken scenarios, unsafe edge cases, hidden behavior changes, and contract regressions.
- Error handling that masks failures or changes observable behavior without clear intent.
- Incomplete fixes that solve a symptom but leave the root cause in place.
- Throwing layer-inappropriate exceptions is an error. If a layer throws exceptions that belong to another layer, highlight it as a review finding.
- Throwing an exception and immediately catching the same exception in the same flow is an error unless it is a real boundary, as [the code rules](../java-kotlin-development/SKILL.md) allow.
- Service-layer code must not throw transport, protocol, controller, HTTP, serialization, or other non-service-layer exceptions.
- Input checks of one operation spread over several classes are a finding: the request shape belongs on the DTO annotations and every other input rule in one validator.

## Regression and Legacy Scope

- For scoped legacy-preservation changes, distinguish newly introduced regressions from pre-existing legacy behavior.
- If the requirement says to preserve legacy behavior, target removed or changed diagnostics, contracts, persisted state, and observable behavior. Do not recommend opportunistic cleanup of old control flow unless the user approved broader cleanup.
- Do not bundle a real regression with an unrelated legacy cleanup. Report the regression as the finding and keep the cleanup as a residual risk only when it matters.
- Verify whether newly inserted guards change the old validation order, error precedence, logs, events, or persisted status before calling the change safe.

## Transactions

- Highlight incorrect `@Transactional` placement, missing transaction boundaries, or overly broad transactions.
- Highlight HTTP calls, messaging, or other external I/O inside transactional flows.
- Highlight flows where writes can become partially applied or inconsistent because the transaction boundary is wrong.
- Highlight transaction scopes that hold locks or database resources longer than necessary.

## Design

- Check that new code follows the project's existing structure, or the layout named by `structure.backend` in the [configuration](../spec-shell/configuration.md) where the project has none, and the layering principles of [the code rules](../java-kotlin-development/SKILL.md#layer-boundaries). Moving existing code is not a finding unless the change was meant to.
- Classes that are too large or own several unrelated responsibilities, judged by the signals below.
- Violations of SOLID, especially Single Responsibility.
- Methods that do several actions and hide important control flow.
- Excessive coupling, too many dependencies, or orchestration mixed with domain logic.

When a class becomes large, review it as a design problem, not only a style problem. Flag the need to split responsibilities into smaller cohesive units.
Treat a class as too large and recommend splitting it when one or more strong signals appear:

- The class has too many dependencies.
- The class exposes too many public methods for one responsibility.
- The class contains several unrelated groups of methods or logic blocks.
- The class owns too many responsibilities even if the implementation is still compact.
- The class mixes orchestration, business rules, validation, mapping, persistence, or integration concerns.
- The class is hard to explain in one sentence.
- Changes for different reasons would affect the same class.
- The methods are long, the control flow is dense, or understanding the class requires holding too much context in mind.

Raw file length can be used only as a supporting signal. Do not rely on a fixed line-count threshold alone.
Package/folder class count is a mandatory design signal. When the change adds classes to a production folder/package that then has more than 7 direct Java/Kotlin classes, recommend placing them in cohesive subfolders/subpackages by responsibility, feature, contract type, or integration boundary. When the folder already had more than 7 before the change, record regrouping its existing classes as a residual risk, since moving them needs approved scope. Do not count tests, generated sources, build output, or fixture-only folders.
Readable code is required. Highlight code that is difficult to read because of poor naming, overloaded methods, dense control flow, unclear branching, or mixed abstraction levels.
Reuse analysis is mandatory in every review. Highlight code that duplicates existing behavior, or reimplements logic that existing classes, methods, helpers, or patterns already provide, unless there is a clear technical reason not to reuse the existing implementation.

## Naming Review

- Apply the [Naming rules](../java-kotlin-development/SKILL.md#naming) to new and renamed identifiers, and to existing ones whose meaning changed. Check types, packages and folders, methods, variables, fields, and database names where applicable, including in migration-only changes.
- When reviewing a whole task, include identifiers introduced by its earlier commits, not only the latest diff. A label found once is checked everywhere it occurs: packages, classes, routes, configuration keys, environment variables, columns, and tests.
- Verify each name against the actual behavior, callers, package contents, or stored data. Flag names that merely repeat a ticket label, imply the wrong responsibility or effect, hide the meaning of a value, or add words without clarifying scope. Similar names in existing code do not justify a misleading name.
- Report naming findings under `Design and Readability`. Cite the identifier and location, explain the mismatch, and suggest a precise replacement. Preserve public and persisted contracts and keep unrelated legacy renames out of scope.

## OOP and Model Consistency

For production Java/Kotlin reviews, read and apply [the OOP and model-consistency checklist](references/oop-and-model-consistency.md). Inspect relevant related types and callers beyond the diff, then evaluate shared contracts, implementation reuse, enum/value ownership, substitutability, encapsulation, and unnecessary abstractions. Follow the checklist's evidence and scope rules; similarity alone is not a finding.

## Specialized Review Checklists

Use these checklists only when the changed code touches the relevant surface. Report only concrete issues with impact.

When a diff can change observable API or event behavior, stored values, constraints, indexes, or a migration, use the relevant contract or storage guidance in read-only review mode. Compare the changed path with the project agreement and its actual consumer or query. An internal refactor that preserves these surfaces stays in the regular JVM review. [Contract and schema design](../contract-and-schema-design/SKILL.md).

### Contracts and Events

- Check new and changed HTTP operations, payloads, and events against [HTTP and event style](../contract-and-schema-design/references/http-and-event-style.md): the project's existing convention first, then `camelCase` fields, version in the path for a new API, tolerant reading of unknown fields, absent equal to `null`, specific status codes, Problem JSON errors for a new API, cursor pagination, complete state in data change events, and no breaking change to existing consumers.
- Highlight invented lifecycle/status values, enum values flattened to ad-hoc strings, or event names that do not match approved business language.
- Highlight repeated payload deserialization, especially routing by one parse and mapping by another parse in the same branch.
- Highlight mappers that receive routing DTOs or adapter-owned discriminator objects instead of typed contracts and domain context.
- Highlight contract expansion when the consumer can restore the data from an existing id and authoritative source.
- Highlight code that ignores header-owned routing, treats missing legacy headers as a new-domain event, or over-gates event type by payload fields when the producer event type is authoritative.
- Highlight helper names that claim a lifecycle side effect, such as failed/completed/pending, when the method does not actually persist or publish that side effect.
- Highlight publication that can precede the commit of the state it announces, publication that one entry point omits or duplicates, and terminal completion persisted before every required result is materialized.

### Persistence and Config

- Highlight outcome wrappers, internal ids, or result records when callers do not branch on them and only need skip/continue or a business key.
- Highlight idempotency keyed by broker coordinates such as topic, partition, and offset instead of a business key backed by a unique constraint.
- Highlight pessimistic locks unless the code proves a row-update invariant that cannot be protected by ordinary lookup, uniqueness, scheduler locks, or idempotency.
- Highlight extra scheduler-lock executors, lease renewal, or local JDBC/transaction timeouts added without an operational need, especially when guarded SQL already protects the rows.
- Highlight database locks or long transaction scopes held around external I/O or long-running work.
- Highlight SQL `LIMIT` without progress through a keyset cursor, checkpoint, or documented in-memory cursor.
- Highlight processing limits that still read and retain the full source payload when the requirement only needs a bounded number of launchable rows.
- Highlight changes to env vars or config sentinel semantics unless an env migration is explicitly in scope.
- Highlight production diagnostic SQL or read-only troubleshooting code that uses mutations, DDL, temp objects, session state, or helper objects without explicit permission.

### Integrations

- Highlight duplicated RestClient pool, timeout, request-factory, or default-header setup when a shared integration configuration already exists.
- Highlight known response shapes fetched as `String` and manually parsed instead of typed DTO responses.
- Highlight integration clients that trim a documented endpoint response to only the first consumer's current fields when the client should own the reusable external contract.
- Highlight generic clients that collect unrelated endpoint methods when the codebase has cohesive domain-specific client boundaries.
- Highlight service facades that only delegate to a lower-level client without adding policy, orchestration, error translation, caching, or contract value.
- Highlight persisted fields named link/url that store an internal storage URI unless the contract explicitly asks for that shape.

### Observability

- Highlight metrics that are not actionable, duplicate existing platform/SDK metrics, or encode service identity in the metric name instead of labels/configuration.
- For a changed outcome counter, trace success and failure against its intended unit (attempt, operation, or completed event). Show the branch that misses or double-counts an increment, including a fallback or retry when relevant.
- Highlight metric labels that are unbounded, derived in multiple places, or assembled by business services only for observability.
- Highlight observability collaborators that reparse business payloads already parsed by the main flow instead of receiving existing domain context.
- Highlight logs that dump full payloads or secrets instead of bounded raw values and the reason for a fallback or failure.
- Highlight new persisted timing fields that use system-default time APIs instead of the project `Clock`.
- Highlight durations that substitute the current time for a missing end timestamp.

### Implementation Signals

- Highlight manual constructors that only assign final Spring dependencies when Lombok constructor injection is the project pattern.
- Highlight Lombok-injected qualified fields when the qualifier is not preserved through project Lombok configuration.
- Highlight positional construction of DTO records and of result records with several fields, especially same-type ones; prefer named builder calls.
- Highlight production constructors or APIs added only to make tests easier.
- After a constructor dependency is added, check context-loading tests and report missing test beans or configuration.
- Highlight method-wide tracing when the change only needed a narrow diagnostic log near the suspect branch or result.
- Highlight optional integration collaborators or tests added to a portable/core fix when the invariant does not require that integration.
- Highlight an external source called more than once while one request is assembled, instead of one loaded data context.
- Highlight a repository that holds queries for another table, and a shared rule that takes caller-computed policy booleans instead of the authoritative input.
- Highlight controllers that parse, loop, or pass transport types such as `MultipartFile` into core.
- Highlight a best-effort step whose catch was narrowed to the integration exception, so a programming error aborts the main flow.
- Highlight options, branches, fixtures, or configuration that exist only for a local stack or one workstation.

## Tests

- Missing tests for new behavior, regressions, or meaningful edge cases.
- Tests that verify implementation details instead of behavior.
- Assertions that are too weak to protect the contract.

## Definition of Done

- Definition of Done check is mandatory in the final review when a spec exists.
- If the spec contains `Definition of Done`, verify every listed condition against the actual implementation, tests, and observable behavior.
- Highlight each DoD item that is not satisfied, only partially satisfied, or cannot be confirmed from the available changes.
- Do not assume DoD completion from intent alone. Validation must be based on code, tests, contracts, configuration, or other concrete artifacts.

## Review Output

Choose the form of the result by who asked for the review:

- **A review the user asked for**, such as a branch, a pull request, a diff, or named files, is delivered as an HTML report in which every finding shows the code it points at. Build it under the [review report rules](references/review-report.md). The request for the review is the approval to write that report.
- **The mandatory self-review after implementation** stays in chat as part of the completion report and creates no files.

Both forms share the rules, severity scale, and section order below.

- Use the same output structure in every review.
- Give every finding a severity and order findings by it:
  - `high`: the change must not be merged as it is. It behaves incorrectly, loses or corrupts data, breaks a contract, or leaves a Definition of Done condition unmet.
  - `medium`: a real defect of tests, design, performance, or maintainability that should be fixed while the behavior stays correct.
  - `low`: a local improvement.
- Include file and line references when available.
- Never use a fully qualified class name, full package path, or other long full reference in review text.
- When referring to code in review text, use only the class name or file name.
- Keep each finding concrete: problem, impact, and why it matters.
- Do not dilute the review with long praise or a changelog-style summary.
- Do not skip empty sections. If a section has no findings, write `not found`.

Use this section order after every review:

1. `Main Findings`
   Logic issues, bugs, regressions, broken contracts, incorrect behavior, error-handling problems, layer-inappropriate exceptions, throw-then-catch flows, legacy-scope regressions, and unjustified code duplication.
2. `Transactionality`
   Transaction boundaries, `@Transactional`, external calls inside transactional flows, and consistency risks.
3. `Unused Code`
   Unused classes, methods, fields, and local variables.
4. `Tests`
   Missing coverage, weak assertions, missing regression tests, and tests that verify implementation details.
5. `Definition of Done`
   Check whether the conditions from the spec `Definition of Done` are fully satisfied. If there is no spec or no DoD section, write `not found`.
6. `Design and Readability`
   Large classes, folders/packages with more than 7 direct production classes, cross-class OOP and SOLID issues, duplicated domain types, broken encapsulation, unnecessary abstractions, mixed responsibilities, too many dependencies, long methods, and code that is hard to read. Apply the dedicated checklist's evidence requirements to structural findings.
7. `Performance and Database`
   N+1, queries in loops, duplicate calls, broad transactions, long-held resources, paging/progress issues, persistence/config risks, and unnecessary external calls.
8. `Residual Risks`
   Important concerns that are not proven bugs yet, but still deserve attention. They carry no severity.

## Skill Maintenance

When changing the OOP review rules, use [the behavioral evaluation cases](evals/oop-review.md). Do not load evaluation answers during ordinary code review.

The HTML report repeats the section order and severity scale of `Review Output`: the section keys and verdict rule in `scripts/review_report.py`, the section titles in `../spec-shell/shell/review.js`. Change them together, then run `python3 -m unittest test_review_report` in `scripts/` and re-stamp the example as the [shell rules](../spec-shell/html-review-shell.md#shell-changes) describe.
