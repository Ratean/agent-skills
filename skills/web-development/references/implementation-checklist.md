# Web Implementation Checklist

## Ownership And Reuse

- Find the existing owner for routes, state, API, forms, styles, and shared controls.
- Search for equivalent behavior and visual patterns before adding abstractions.
- Extend a shared API with a small variant rather than cloning components or CSS.
- Keep state at the narrowest stable owner and avoid mirrored sources of truth.

## TypeScript And Data

- Model external inputs as untrusted and validate at boundaries.
- Use discriminated unions and exhaustive handling for meaningful state machines.
- Preserve serialization, date/time, number, locale, optional/null, and error semantics.
- Avoid `any`, unsafe casts, implicit coercion, and lossy map/object transformations.
- Keep query keys, cache invalidation, optimistic updates, cancellation, and retry behavior coherent.

## Framework Runtime

- Check render loops, unstable dependencies, stale closures, cleanup, and race conditions.
- Keep client-only APIs out of server execution and hydration-sensitive render paths.
- Avoid unnecessary waterfalls, duplicate fetching, oversized client bundles, and blocking work.
- Preserve error boundaries, suspense/loading behavior, navigation/reload, and deep links.

## UI And Accessibility

- Use semantic elements and existing controls before custom interaction primitives.
- Keep focus visible and restored correctly across dialogs, menus, routes, and async state.
- Support keyboard behavior, screen-reader naming, disabled/busy semantics, and error association.
- Verify responsive fit, overflow, long text, zoom, text scaling, reduced motion, and touch targets.
- Animate transform/opacity where practical; avoid layout-shifting decorative motion.

## Validation

- Run exact repository commands and report their scope.
- Add browser evidence for forms, navigation, canvas, drag/drop, popovers, responsive changes, or browser APIs.
- Inspect console errors, failed requests, hydration warnings, and missing assets.
- Check changed `.ts`, `.tsx`, `.js`, `.jsx`, and `.css` sizes against repository limits.
- Review the final diff and preserve unrelated user changes.
