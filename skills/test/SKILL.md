---
name: test
description: 'Use this skill to write and modify Java and Kotlin backend tests following project rules for unit and integration tests, mocking, assertions, and test structure. For Kotlin Multiplatform mobile tests use `kotlin-multiplatform-test`.'
metadata:
  version: "1.0"
---

# Scope

Use this skill only for Java and Kotlin test-writing rules in existing projects. Project rules in `AGENTS.md` take precedence.

- Communicate with the user in the language of the conversation unless `AGENTS.md` sets one.
- Write all code and technical artifacts in English.

# Approved Scope

- An approved implementation step or substep that explicitly includes test creation or modification counts as approved test scope.
- Updating existing tests only so they compile and wire a production change's new constructor dependencies is part of that production change and needs no separate approval.
- Keep focused tests with the implementation that owns the changed behavior.

# Test Rules

## General

- Prefer JUnit Jupiter (JUnit 5 or later).
- Tests must verify behavior and contract, not implementation details.
- Keep tests deterministic, isolated, and readable.
- One test = one behavior.
- Test a behavior at the lowest level that owns it. Narrow forwarding or header compatibility is tested at service or policy level unless controller behavior is the target.
- When a change is specific to one flow, add a negative regression test proving that a neighboring flow keeps its behavior.
- Keep assertions independent of unspecified ordering, such as the iteration order of a map that has no order contract.
- Automated tests cover only behavior they can observe, such as clean-database startup through migrations. Live schema equality, database privileges, environment reconciliation, and first-deployment baseline behavior are proven with schema snapshots, diffs, command outcomes, and environment evidence, not presented as test coverage.

## Unit Tests

A unit test covers one class in isolation.

- Use `MockitoExtension`.
- Mock every dependency of the class under test.
- Do not start Spring context in unit tests.
- Create the target class directly in the test.
- Test behavior, inputs, outputs, and meaningful side effects.
- Test names must describe behavior.
- In Java tests, use `@DisplayName` with an English description of what the test does.

## Mocking

- What gets mocked depends on the test kind: every dependency of the class in a unit test, only the external boundaries of the service in an integration test.
- Verify only meaningful interactions.
- Do not over-verify internal implementation details.
- Do not duplicate assertions with excessive interaction checks.

## Test Structure

- Use clear `Arrange / Act / Assert` structure.
- Keep test data close to the test that uses it.
- Use builders or factories only when they reduce noise.
- Do not hide important test data in distant helpers.
- Do not create generic test utility classes without repeated need.

## Assertions

- Assertions must be explicit and readable.
- Assert business results, not only `not null`.
- Verify the relevant contract fully for the tested scenario.

## Integration Tests

An integration test runs the real components of this service together and replaces only what lies outside it.

- Use integration tests only for real integration boundaries.
- Keep every component of this service real: controllers, listeners, services, mappers, and their wiring.
- Replace the external boundaries: the database, outbound HTTP, Kafka, and other external systems. Replace each with a mock or with a local stand-in such as a stub server or a test container.
- Verify real integration behavior, not a mocked copy of it.
- Keep integration coverage focused on the contract being validated.
- Database: when the test starts Spring context, mock the repositories unless the test specifically targets repository behavior. Use a database container only for repository tests and database-specific behavior.
- Outbound HTTP: use `WireMock`.
- Kafka and other integrations: discuss the testing approach with the user before choosing the solution.
