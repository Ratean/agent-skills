# Mobile Design Workspace

Keep visual design next to the feature or active-change `spec.html`, and link `design/manifest.md` from the spec. With `design.tool: none`, write the contract into the spec's Experience tab and keep `design/` only for assets:

```text
design/
  manifest.md
  direction.md
  tokens.md
  components.md          # conditional
  screens/
    <screen-slug>.md
  mockups/
    shared/
    android/
    ios/
  assets/
```

# `manifest.md`

```md
# Design manifest

- Feature/change:
- Confirmed product source:
- Experience contract:
- Affected screens/states:
- Supported platforms/devices:
- Existing design-system source:
- Design tool and hand-over: tool, source location, exact frame/board/artboard/prototype screen per screen/state/platform row
- Direction: direction.md
- Tokens: tokens.md or existing project references
- Components: components.md / unchanged
- Screen contracts: screens/*.md
- Mockups: tool exports or prototype screenshots / justified exemption
- Asset briefs: paths / none
- Screenshot matrix: table
- Self-review verdict: READY_FOR_APPROVAL / REVISION_REQUIRED / USER_DECISION_REQUIRED
- Self-review evidence:
- Design approval: link to the `DESIGN_APPROVED` record in the spec's Experience tab (the only approval record)
```

# `direction.md`

Document purpose, desired user feeling, information hierarchy, layout strategy, theme behavior, adaptive behavior, platform parity/differences, accessibility approach, and restrained motion policy. Do not restate business requirements.

# `tokens.md`

Describe primitive values only when needed, then semantic roles and component mapping. Cover color, typography, spacing, shape, elevation, and motion. Reference existing project tokens rather than duplicating them.

# `components.md`

For every added/changed component record intent, anatomy, content rules, variants, states, interaction, semantics, adaptive behavior, and Android/iOS mapping. Do not represent controls as images.

# `screens/<screen>.md`

```md
# <Screen>

## Purpose and linked experience states
## Information hierarchy
## Layout and components
## State matrix
## Actions and feedback
## Android mapping
## iOS mapping
## Accessibility and scalable content
## Theme/adaptive behavior
## Assets
## Tool frames and mockups
## Visual acceptance criteria
```

# Mockups

Use PNG mockups (tool exports or prototype screenshots, see `design-tools.md`) for new or substantially redesigned screens. Store shared intent under `mockups/shared` and platform-specific renderings under `android` or `ios`. A small local change may omit a mockup only when `manifest.md` states why textual visual criteria are sufficient.

# Evidence

Implementation screenshots belong under:

```text
evidence/visual/<step-id>/
  manifest.md
  android/
  ios/
```

Each manifest row records screen/state, platform, device/size, theme, font scale, locale, build/ref, screenshot path, and matching approved design artifact.
