---
name: kotlin-multiplatform-test
description: Write and modify tests for Kotlin Multiplatform and Compose Multiplatform mobile applications targeting Android and iOS. Use for commonTest, platform tests, coroutine and Flow behavior, state holders, repositories, expect/actual adapters, Compose UI semantics, navigation, lifecycle, permissions, persistence, and cross-platform contract coverage, and for running automated UI flows (such as Maestro) on Android emulators, iOS simulators, or devices. For Java or Kotlin backend tests use `test`.
metadata:
  version: "1.1"
---

# Scope

Implement only explicitly requested or approved KMP mobile test changes.

- Communicate with the user in the language they use; documents written for people follow the configured [`languages`](../spec-shell/configuration.md) (default English).
- Write test code, names, fixtures, and technical artifacts in English.
- Follow applicable project rules and the approved spec step.

# Execution Mode

- Execute approved KMP test work directly in the current session.
- An approved step or substep that explicitly includes test changes counts as approved test scope.
- Keep focused tests in the normal implementation phase; execute separately approved test-only work directly too.
- Do not modify production code unless that scope is separately approved through `kotlin-multiplatform-development`.
- After test changes, apply `mobile-code-review` as a local self-review.

# Decision Escalation

- Return `USER_DECISION_REQUIRED` instead of changing production code when testability requires a new seam, API, dispatcher, clock, lifecycle owner, dependency, or source-set change outside the approved test scope.
- Include code evidence, affected targets/source sets, options, recommendation boundary, behavior/scope impact, and validation impact.
- Ask the user directly.

# Test Strategy

- Inspect existing test source sets, libraries, Gradle tasks, and project conventions before choosing tools.
- Do not add a test library, runner, plugin, or target unless it is captured in the `SPEC_APPROVED` step. Route an unexpected change back to the specification as an advisory under the `spec` skill's execution rules.
- Put a test in the highest portable source set that owns the behavior.
- Test platform adapters in their platform test source set.
- Keep tests deterministic, isolated, and behavior-focused.
- One test should protect one observable behavior or contract.
- Prefer fakes for repositories, clocks, dispatchers, file systems, and platform gateways when they make behavior clearer.
- Use mocking only when the project already uses it or a fake would obscure the contract.
- Do not over-verify internal calls or implementation order.

# Shared Tests

- Use `commonTest` for portable domain, use-case, state-transition, mapping, serialization, and repository-contract behavior.
- Use `kotlin.test` unless the project has an approved alternative.
- Test success, empty, failure, retry, cancellation, and boundary cases required by the feature.
- Verify complete typed results and state transitions, not only non-null values.
- Keep fixtures close to the scenario unless repeated use justifies a focused factory.

# Coroutine and Flow Tests

- Use the project coroutine test facilities and virtual time when available.
- Control dispatchers, time, and completion explicitly.
- Verify intermediate and terminal states when observable.
- Test cancellation propagation and ensure cancellation is not converted into a user failure.
- Detect duplicate collectors, repeated work, stale emissions, and one-off effects replayed as durable state when relevant.
- Avoid real delays, wall-clock dependence, uncontrolled background scopes, and timing-based sleeps.

# Platform Tests

- Test Android-only behavior in the appropriate JVM or instrumented source set based on the real API boundary.
- Test Apple-specific adapters through the available iOS/native test target or an isolated common contract fake where direct platform execution is unavailable.
- Verify the shared contract for every `actual` implementation affected by the change.
- Cover permission denial, cancellation, unavailable capability, lifecycle interruption, and resource cleanup when relevant.
- Do not claim Android/iOS parity from a shared test alone.

# Compose UI Tests

- Test observable semantics and user behavior rather than composable internals.
- Find nodes by semantic role, label, text, or test tag consistent with project conventions.
- Cover required loading, empty, content, error, retry, disabled, and permission states.
- Verify user events, navigation signals, accessibility semantics, list identity, and restored state when relevant.
- Avoid brittle assertions on incidental hierarchy, pixel coordinates, or implementation-only node structure.
- Use screenshot/golden tests only when already supported or explicitly approved.

# Data and Integration Tests

- Test serialization and persisted-schema compatibility with representative fixtures when contracts change.
- Test migrations with old-version fixtures when local schema changes.
- Use real integration tests only at the boundary they validate.
- Do not replace a real contract test with a mocked copy of the same implementation.
- Keep network, file, database, and SDK tests bounded and deterministic.

# Test Structure

- Use descriptive English test names.
- Keep Arrange, Act, and Assert phases easy to scan.
- Make relevant inputs and expected outputs explicit.
- Avoid generic test utilities without repeated, proven need.
- Do not expose or add production APIs only for tests.

# Device and Simulator Runs

Build, boot, and install often cost more than the scenarios themselves, so settle what can be seen by eye before starting automated flows. A request only to run existing flows authorizes the run, not test or production changes.

1. **Walkthrough first.** For new or changed UI, open every affected screen and state once on each affected platform, including its gestures and, where text or layout changed, the largest supported text size. Compare it with the approved design and fix all findings together. Start automated flows when no known finding remains.
2. **Independent flows.** Split a new flow by screen or user goal, each starting from its own clean state, so one failure leaves the other results usable.
3. **Affected scope only.** Select the flows the change affects. Run them in the default configuration; check dark theme and large text only on screens whose colors, text, or layout changed, not by replaying every flow in each configuration.
4. **One run for the affected platforms.** When shared code or both platforms changed, run Android and iOS in one command, in parallel if the project's runner and the machine support it. When only platform-specific code changed, run that platform and report the other as not run. State the expected duration from earlier reports before starting; without reports, say it is unknown and record the actual duration for next time.
5. **Rerun what failed and what the fix touched.** After a failure, collect every failure of that run and fix them together. Then repeat, per platform and configuration, the flows without a passing result and the passed flows whose screens or shared code the fixes changed. An earlier pass stays valid only when no later change affects it.
6. **Overrun means diagnosis.** When a run takes about three times its expected duration, or stops making progress when no estimate exists, stop it and find the cause in evidence (host sleep log, load, device and runner logs) before starting another. Report a cause to the user only after that evidence confirms it; until then call it a hypothesis.

# Validation and Completion

- Run the narrowest relevant test tasks first, then the approved broader matrix.
- Report exact Gradle tasks, targets, devices/simulators, and results.
- State explicitly which platform tests did not run.
- Return a concise completion report containing the approved step, test diff, covered DoD items, exact target-specific commands/results, remaining unverified surfaces, and local self-review findings.
