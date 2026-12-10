# Web Design Workspace

Keep the workspace next to the `spec.html` it belongs to: `spec/<feature>/design/` or `spec/<feature>/changes/active/<change>/design/`. The spec links `design/manifest.md`.

With `design.tool: none`, write the contract below into the spec's Experience tab instead and keep `design/` only for assets.

```text
design/
  manifest.md
  direction.md
  tokens.md
  components.md       # only when shared/new component contracts change
  screens/
    <route-or-flow-state>.md
  mockups/            # optional exploration, tool exports, prototype screenshots
  assets/             # optional; one design/assets/<asset-id>/asset.yaml per asset (see web-asset-generation)
```

## manifest.md

- feature/change and current design status;
- artifact index;
- confirmed source material;
- design tool and hand-over: source location and the exact frame, board, artboard, or prototype route per row (see `design-tools.md`);
- viewport/state/theme matrix;
- asset provenance: links to each `assets/<asset-id>/asset.yaml`;
- unresolved decisions;
- local self-review verdict (`READY_FOR_APPROVAL`, `REVISION_REQUIRED`, or `USER_DECISION_REQUIRED`) and evidence;
- a link to the `DESIGN_APPROVED` record in the spec's Experience tab, which is the only approval record;
- links to post-implementation evidence (see [Evidence](#evidence)) and the `VISUAL_ACCEPTED` verdict.

## direction.md

- user and task context;
- visual hierarchy and density;
- layout strategy and responsive transformation;
- content priorities;
- interaction and motion principles;
- explicit non-goals.

## tokens.md

Document only additions or changes. Reference existing repository tokens by name. Include color roles, typography roles, spacing, radius, elevation/glass/surface behavior, focus treatment, and motion tokens only when relevant.

## components.md

For each changed/new shared component define anatomy, variants, states, keyboard behavior, semantics, responsive behavior, content limits, and reuse boundary. Do not create a component contract for a one-off arrangement unless it removes real duplication.

## screens/*.md

Each screen/flow state records:

- route/context and purpose;
- hierarchy and content order;
- state-specific behavior;
- desktop/tablet/mobile layout rules;
- overflow and long-content behavior;
- keyboard/focus/accessibility semantics;
- reused components and tokens;
- tool frame, mockup, and evidence links;
- acceptance checks.

## Evidence

Implementation screenshots live beside `spec.html`, outside `design/`, and are linked from the step:

```text
evidence/visual/<step-id>/
  manifest.md
```

Each manifest row records route, viewport, state/setup, theme, browser/runtime, build/ref, screenshot path, console/network status, and the matching approved design artifact.
