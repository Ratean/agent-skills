# Web Test Matrix

## Choose The Layer

| Behavior | Primary layer | Escalate when |
| --- | --- | --- |
| Pure transform, serializer, validation, reducer | Unit | Framework/runtime behavior matters |
| Component states and user interaction | Component | Real layout, navigation, browser API, or network stack matters |
| Query/cache/API/provider/persistence boundary | Integration | Full browser lifecycle or download/upload behavior matters |
| Route, form, dialog, canvas, drag/drop, file, responsive flow | Browser | Cross-service or deployed environment is required |
| Visual contract | Browser screenshot evidence | Motion or browser rendering requires video/manual evidence |

## Required Risk Cases

Choose relevant cases:

- initial/loading/success/empty/error/retry;
- stale response, cancellation, duplicate submit, optimistic rollback, and race ordering;
- missing/invalid/large/localized input;
- permission/auth/session expiry and authorization denial;
- reload, deep link, back/forward, route transition, and unsaved state;
- keyboard-only operation, focus entry/return, screen-reader names, disabled/busy, and error association;
- narrow/wide viewport, overflow, long text, zoom, text scaling, reduced motion, and theme;
- upload/download MIME, filename, failure, cleanup, and object URL lifecycle;
- canvas/drag coordinates, zoom, pixel ratio, nonblank rendering, and selection state.

## Test Quality

- Query by role/name/text/state before implementation selectors.
- Prefer real user events over calling handlers.
- Mock at external boundaries, not inside the unit under test.
- Avoid arbitrary sleeps; await observable state.
- Use builders for complex data but keep each test's relevant values visible.
- Do not overuse snapshots for behavior or dynamic visual trees.
- Reset fake timers, mocks, DOM, storage, query clients, servers, and globals.

## Browser Evidence Manifest

Record route, viewport, state/setup, browser/runtime, build/ref, screenshot/video path, console/network status, and validated contract for every required row. For a step of a `spec.html`, keep the manifest and images in `evidence/visual/<step-id>/` beside it.
