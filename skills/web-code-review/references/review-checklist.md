# Web Review Checklist

## Correctness And State

- Requirements and exclusions match the diff.
- Inputs, null/optional values, localization, dates/numbers, serialization, and error semantics are preserved.
- Async work handles cancellation, stale responses, duplicate actions, retries, optimistic rollback, and cleanup.
- Derived state is not duplicated; effects do not create render loops or stale closures.
- Navigation, reload, deep links, back/forward, and unsaved state behave coherently.

## Contracts And Security

- API payloads, status/error handling, auth/session, authorization, idempotency, and cache keys match real contracts.
- User-controlled content is safe from XSS/injection and unsafe URL/file handling.
- Sensitive data is not leaked to logs, notifications, URL state, storage, analytics, or client bundles.
- Upload/download MIME, limits, filenames, object URLs, and cleanup are correct.

## UI And Accessibility

- Semantic elements, names, roles, states, and error associations are correct.
- Keyboard flow, focus entry/return, visible focus, disabled/busy behavior, and escape/outside-click semantics work.
- Loading, empty, error, selected, open, drag, overflow, long text, narrow viewport, zoom, and reduced-motion states are covered.
- Shared design components, tokens, styles, and motion are reused; no parallel visual contract exists.
- Screenshot evidence matches the exact implementation and approved design.

## Framework And Performance

- Server/client boundaries and hydration are safe.
- Fetching avoids waterfalls, duplication, stale invalidation, and accidental refetch loops.
- Rendering avoids unnecessary broad subscriptions, unstable props, heavy synchronous work, and oversized client imports.
- Lists use stable identity; portals/observers/listeners/timers are cleaned up.
- Bundle, image/font loading, canvas/media, and browser compatibility risks are addressed.

## Tests And Validation

- Tests assert user-observable behavior at the appropriate layer.
- Regression, errors, races, keyboard/focus, and integration boundaries are covered by risk.
- Exact lint/typecheck/test/build/browser commands and results are current.
- Console, network, responsive screenshots, and accessibility evidence exist where required.
- Unverified surfaces are explicit.

## Maintainability

- No duplicated logic, component, style, fixture, or state owner was introduced.
- Types are strict; casts and non-null assertions are justified.
- Files/folders respect repository responsibility and size limits.
- Public APIs are minimal and naming matches the domain.
- Specs/design/docs are synchronized and unrelated changes are absent.
