# OOP and Model Consistency Review

Apply this checklist to production Java/Kotlin changes. Review relationships between types, not only individual class bodies. Preserve the skill's read-only boundary and approved legacy scope.

## Inspect Related Types and Callers

1. Identify the changed classes, interfaces, enums, and value objects, their responsibilities, and the behavior affected by the diff.
2. Use targeted repository searches for the same operations, business rules, value sets, implementations, factories, and mappings. Start with the affected feature and its dependencies; follow concrete relationships across packages rather than auditing the entire repository.
3. Read relevant candidate implementations, their callers, and behavior tests. Search outside the diff even when a counterpart is unchanged. Compare business meaning, invariants, control flow, inputs/results, error behavior, and side effects; matching names or fields alone does not establish equivalence.
4. Evaluate the applicable checks below. A small class still needs relationship analysis; file size and the number of implementations are not decision thresholds.
5. Report introduced or aggravated issues, including a new copy of existing behavior. Keep unrelated pre-existing cleanup outside findings unless broader design review is explicitly requested. If the counterpart or its contract is unavailable, state the search limitation instead of claiming equivalence.

## Shared Contracts and Polymorphism

- Look for classes serving the same caller-facing role without an adequate common contract. Repeated concrete-type dispatch, casts, `instanceof`/`is`, or parallel branches in callers can reveal a missing interface or strategy.
- Establish the common operation and its preconditions, outcomes, error semantics, and side-effect guarantees before recommending a shared interface. Show which caller branches or concrete dependencies it would remove.
- Distinguish behavior dispatch from legitimate boundary mapping or exhaustive handling of a closed Java/Kotlin sealed hierarchy. A single `switch`/`when` is not automatically an OCP violation.
- An interface unifies a contract; it does not eliminate copied implementation. Evaluate shared behavior separately.

## Shared Implementation and Inheritance

- Look for the same business rule, validation, state transition, mapping, or processing algorithm maintained independently in multiple classes. Identify the common behavior and the meaningful variation points, even when copies have different names or incidental syntax.
- Prefer an existing cohesive owner when one fits. Otherwise compare a shared function/component through composition with an abstract base class. Recommend the smallest option that centralizes the rule without coupling unrelated responsibilities.
- Use a base class when the implementations genuinely share a stable algorithm or state/invariants and every subtype satisfies the common contract. Check constructor dependencies, protected mutable state, hook ordering, and side effects; reducing repeated lines alone does not justify inheritance.
- Check whether extraction would mix business lifecycles, transactions, security policies, or independently owned integrations. Keep separate policies separate and share only the genuinely common mechanism when appropriate.

## Enums, Value Objects, and Domain Ownership

- Compare enums, constants, and value objects representing the same apparent concept. Inspect value meanings, valid transitions, validation, ownership, and release/version lifecycle, not just matching members.
- Highlight duplicated domain types when callers need repeated identity-like conversions, parallel validation, or synchronized edits to express one concept within the same ownership boundary. Consider one authoritative enum/value object and deliberate boundary mappings.
- Preserve distinct transport, persistence, provider, and domain representations when their contracts or lifecycles differ. Identical labels such as `PENDING` or `FAILED` do not prove identical semantics; many-to-one mappings can be intentional.
- Before recommending consolidation, check serialized values, database representation, unknown-value handling, and dependency direction. Do not make the domain depend on an external provider's enum or change public/persisted contracts just to remove a type.

## SOLID and Encapsulation Signals

| Check | Concrete signals to investigate |
| --- | --- |
| SRP | Independent business policies or infrastructure concerns share one class and force unrelated consumers or tests to change together. |
| OCP | Adding another implementation of the same role requires repeating the same dispatch change across multiple callers; behavior belongs with an implementation or explicit policy. |
| LSP | An implementation strengthens preconditions, weakens promised results, introduces unsupported operations, or changes error/side-effect guarantees that callers rely on. |
| ISP | Consumers depend on unrelated operations, or implementations need empty methods, meaningless default results, or unsupported-operation exceptions to satisfy an interface. |
| DIP | Business decisions depend directly on transport/provider/framework details, making policy changes require adapter changes or infrastructure setup; evaluate a meaningful boundary, not interfaces for every class. |
| Encapsulation | Callers reproduce object invariants, mutate exposed collections/state, or coordinate setter sequences that allow invalid states. Check the real mutation path before claiming an invariant can be bypassed. |

These are investigation signals, not a quota of findings. Explain the concrete consequence rather than reporting only a principle's name.

## Unnecessary Abstractions and False Positives

- Check existing and newly proposed abstractions for mode flags, unrelated dependencies, empty hooks, downcasts, and subclass exceptions. These can expose a false common responsibility; composition or separate types may be clearer.
- Similar DTO fields, one-method classes, or a small number of implementations do not independently justify either introducing or removing an interface. A single implementation can still represent a real ownership or integration boundary.
- A shared abstraction must reduce duplicated knowledge, caller branching, or meaningful coupling. Avoid generic base services, speculative plugin frameworks, and cross-domain shared modules introduced only for possible future reuse.
- Respect intentional separation documented in current contracts and tests. When two similar pieces have different rules, retain those differences rather than weakening the common contract to accommodate both.

## Finding Evidence and Placement

For an actionable structural finding, include the affected class/type names with file/line references, the shared rule or violated contract, the observable or maintenance consequence, and the smallest justified correction. Cite both sides of a duplication finding and anchor it to the introduced or aggravated code.

Proven duplicated ownership can be a finding without an existing runtime failure: identify the exact rule or mapping that now needs coordinated edits and why separation is not justified. Speculation that classes might diverge someday is insufficient. Assign severity from the demonstrated impact, not from the SOLID label.

Use `Design and Readability` for structural issues and `Main Findings` when there is a concrete behavioral defect. Report one root cause once, not once per principle. Preserve the existing output sections and `not found` convention; put material search/evidence limitations in `Residual Risks`, without inventing findings to fill a checklist.
