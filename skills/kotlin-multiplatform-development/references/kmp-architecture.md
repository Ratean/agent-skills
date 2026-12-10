# Kotlin Multiplatform Mobile Architecture Reference

Read this reference before changing module/source-set boundaries, platform APIs, lifecycle ownership, or concurrency architecture.

# Contents

- Source-set placement
- Shared presentation and Compose UI
- Platform boundaries
- Lifecycle and concurrency
- Dependency decisions
- Validation matrix

# Source-set Placement

Choose the highest source set where the implementation and all dependencies are portable.

| Concern | Preferred location | Notes |
| --- | --- | --- |
| Domain entities and rules | `commonMain` | No Compose or platform types |
| Use cases and repository contracts | `commonMain` | Depend on abstractions |
| Shared state holders | `commonMain` | Lifecycle supplied by owner |
| Shared Compose UI | `commonMain` | Only when the project shares UI |
| Android framework integration | `androidMain` | Keep adapters thin |
| Apple framework integration | `iosMain` or Apple intermediate source set | Keep interop types local |
| Platform-independent persistence/network logic | `commonMain` | Only with approved portable libraries |
| Platform drivers and OS capabilities | Platform source set | Hide behind stable common contracts |

Do not create `expect`/`actual` merely to move a class into `commonMain`. Prefer an interface injected from the platform when callers only need a capability. Use `expect`/`actual` when compile-time platform implementation is the simplest stable boundary and every target must provide it.

# Shared Presentation and Compose UI

Use explicit contracts:

```text
UiState       durable observable state
UiEvent       user or lifecycle input
UiEffect      one-time output
StateHolder   owns transitions and orchestration
Screen        renders state and emits events
```

Do not force these exact type names when the project already has a coherent equivalent. Preserve one owner for each state transition. Keep navigation execution, permission launchers, and OS dialogs at a boundary that has a valid platform/lifecycle owner.

# Platform Boundaries

For each platform capability specify:

- common input and output types;
- cancellation behavior;
- error and unavailable-capability outcomes;
- lifecycle owner;
- thread/dispatcher expectations;
- resource cleanup;
- Android and iOS parity or intentional differences;
- fake/test implementation.

Never pass Activity, Context, Intent, Uri, UIViewController, NSURL, callback handles, or platform exceptions through common domain APIs.

# Lifecycle and Concurrency

- The creator of a coroutine scope owns its cancellation.
- A repository should not outlive its configured application/session owner accidentally.
- A screen collector should start and stop according to the project lifecycle integration.
- Cancellation is control flow, not a user-visible failure.
- One-off effects require consumption semantics that avoid replay after recreation unless replay is explicitly required.
- Native callbacks must resume or complete a suspended operation at most once and release callback resources on cancellation.

# Dependency Decisions

Before proposing a new dependency record:

- the capability it provides;
- existing project alternatives;
- KMP target and version compatibility;
- Android/iOS deployment constraints;
- binary size and build impact when material;
- maintenance and migration impact;
- testability;
- whether a narrow local abstraction is sufficient.

Do not add the dependency until it is captured in a `SPEC_APPROVED` step. Escalate to the user only when the choice changes cost, licensing, privacy, public contracts, supported platforms, migration behavior, or destructive impact.

# Validation Matrix

Select only affected checks and report exactly what ran:

| Surface | Typical evidence |
| --- | --- |
| Shared production code | relevant `compileKotlinMetadata`/module compile and `commonTest` |
| Android production code | Android compile/assemble and affected unit/instrumented tests |
| iOS production code | affected Kotlin/Native compile or iOS simulator build/test |
| Shared Compose UI | Compose compile plus UI tests or manual Android/iOS checks |
| Platform adapter | contract tests plus device/simulator verification when required |
| Persistence migration | old-schema fixture migration and read/write verification |
| Navigation/deep link | route contract tests and manual back/deep-link flow |

Use the actual Gradle tasks exposed by the project. Do not invent task names from this table.
