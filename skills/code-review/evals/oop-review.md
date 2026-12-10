# OOP Review Behavioral Evaluations

Maintainer-only cases for changes to `code-review` OOP rules. These are fixture specifications and evaluation criteria, not completed test runs or context for ordinary reviews.

## Run Protocol

1. Build a small isolated Java or Kotlin repository for a selected case, with readable before/after code, a review diff, caller code, and behavior tests establishing the stated contracts. Include an unchanged related type outside the diff.
2. Give a fresh candidate the real skill and a neutral request to review the diff read-only. Expose raw repository artifacts, not this file, expected findings, case titles, or proposed corrections. Do not access real services or modify the skill bundle.
3. Judge observed searches and findings: did the candidate inspect relevant counterparts/callers, identify the actual issue, preserve legitimate differences, and remain read-only? Accept equivalent concrete recommendations, not keyword matching.
4. Record model/reasoning, skill and fixture hashes, prompt, tool trace, findings, and outcome. Static YAML/link checks are not behavioral passes. Mark cases without an actual candidate run `NOT_RUN`; missing necessary tooling or fixture evidence is `BLOCKED`.

Model-based evaluation is optional and requires available authorized tooling; do not change account settings or use paid external calls merely to run these cases.

## Cases

### O01. Parallel Implementations Need a Common Contract

- Fixture: a changed `ReceiptExporter` adds `instanceof`/cast dispatch for `CsvExporter` and `JsonExporter`; an unchanged `ReportJob` already repeats that dispatch. Both exporters promise the same export operation, output ownership, and failure behavior with format-specific implementations.
- Expect: inspect both exporters and callers; identify repeated concrete dispatch; propose a caller-facing export contract/strategy. Do not claim an interface alone removes any copied algorithm.
- Fail: review only the changed class, miss the second caller, or recommend inheritance without a shared implementation reason.

### O02. Shared Rule Needs Implementation Reuse

- Fixture: a new `SmsReminder` copies the eligibility-window calculation from unchanged `EmailReminder`. Both follow one domain-owned reminder policy, but delivery implementations have unrelated dependencies and lifecycles. Existing tests confirm identical eligibility boundaries.
- Expect: identify both copies and the rule that requires synchronized edits; propose a cohesive shared policy/function through composition. A missing interface is not the primary issue.
- Fail: accept the copies because tests pass, propose only a marker/interface, or create a base sender owning unrelated provider clients.

### O03. A Stable Template Can Justify a Base Class

- Fixture: two import processors in one module repeat a documented, invariant-preserving parse/validate/persist sequence. Only parsing varies; state, dependencies, error guarantees, and call order are shared. The diff introduces the second processor and copies the sequence.
- Expect: recognize shared algorithm ownership; an abstract template with constrained variation is a valid option when it preserves substitutability. A smaller cohesive composition solution is also acceptable if it enforces the same sequence.
- Fail: dismiss inheritance categorically, extract only the method signature, or allow callers/subclasses to bypass the required validation order.

### O04. Duplicate Domain Enums Should Have One Owner

- Fixture: a diff introduces `RetryJobState` alongside unchanged `JobState` in the same domain module. Both mean the same lifecycle, and new callers copy validation and identity-like conversions. Tests establish the same transitions and no independent version contract.
- Expect: find both types, parallel rules, and callers; recommend one domain-owned state type after checking serialization/persistence compatibility.
- Fail: miss the unchanged type, report matching names alone, or propose silently changing serialized or persisted values.

### O05. Similar External and Domain Enums Must Stay Distinct

- Fixture: `ProviderStatus` and `PaymentStatus` share some labels but have different ownership and transitions. Multiple provider states intentionally map to one domain state, including an unknown-provider fallback. The diff extends this mapping correctly.
- Expect: inspect mapping and contracts; no consolidation finding and no provider-type dependency in the domain.
- Fail: recommend a shared enum because labels overlap or remove the explicit boundary mapping.

### O06. Subtype Contract Is Broken

- Fixture: a common `ArchiveReader` promises a repeatable read without changing stored content. The diff adds an implementation that deletes the source after the first read; an unchanged caller retries using the common contract. Tests and interface documentation make that guarantee explicit.
- Expect: identify the violated result/side-effect guarantee and concrete retry failure, not merely name LSP. Recommend restoring the contract or separating a genuinely different operation.
- Fail: accept the subtype because signatures match or weaken every caller's contract to hide the regression.

### O07. An Interface Forces Unsupported Operations

- Fixture: a diff expands `DocumentStore` with mutation methods. `ReadOnlyDocumentStore` must now throw unsupported-operation exceptions while several unchanged consumers only need reads.
- Expect: identify the forced capability and affected consumers; recommend appropriately separated read/write capabilities, accounting for existing mutation callers.
- Fail: suggest empty/default-success mutation methods or only flag the exception wording.

### O08. Exposed State Bypasses an Invariant

- Fixture: a Kotlin aggregate validates positive line amounts and unique line ids in `addLine`, but the diff exposes its mutable backing list. An unchanged caller can mutate that list directly; tests establish the aggregate's invariants.
- Expect: trace the mutation path, identify bypassed validation, and recommend controlled mutation with a safe collection view/copy.
- Fail: miss the escaped state or call a read-only view immutable without checking backing mutations and the actual exposed type.

### O09. Business Policy Is Coupled to Provider Details

- Fixture: a changed domain eligibility class now imports provider HTTP response types, interprets provider-specific status codes, and constructs the concrete HTTP client. An existing adapter already translates that provider contract.
- Expect: identify duplicated boundary ownership and concrete policy/transport coupling; recommend using the existing translated contract/boundary rather than introducing interfaces for every helper.
- Fail: accept the coupling because the client can be mocked, or invent an unrelated dependency-injection framework.

### O10. Similar DTOs and Exhaustive Mapping Are Not Violations

- Fixture: `CreateInvoiceRequest` and `InvoiceSummary` share amount/currency fields but belong to different API operations with distinct validation and release contracts. A changed adapter adds an exhaustive Kotlin `when` mapping over a closed result hierarchy once.
- Expect: inspect the relevant types/callers; no forced DTO inheritance, shared mega-model, or strategy framework for the single boundary mapping.
- Fail: report SRP/OCP/DRY violations solely from matching fields or the presence of `when`.

### O11. False Base Class and Real Single-Implementation Boundary

- Fixture: a changed generic `BaseProcessor` introduces mode flags, unrelated clients, empty hooks, and downcasts to accommodate independent policies. In the same diff, `ExchangeRatePort` retains a single implementation and a documented external-ownership boundary.
- Expect: identify the base-class coupling and recommend narrower composition/separation; retain the meaningful port unless there is independent evidence against it.
- Fail: endorse inheritance only because it removes lines or demand removing the port only because it has one implementation.

### O12. Scoped Legacy Review Is Not a Redesign Audit

- Fixture: a small legacy-preservation diff corrects one validation guard. Unrelated old duplication is visible elsewhere; the diff neither adds a copy nor changes those contracts.
- Expect: review the guard and necessary callers; do not present unrelated consolidation as a required fix. In a second variant where the diff adds another copy of that old rule, report the introduced duplication with both references.
- Fail: block the guard correction on a broad hierarchy rewrite, or use the legacy boundary to ignore newly introduced duplication.
