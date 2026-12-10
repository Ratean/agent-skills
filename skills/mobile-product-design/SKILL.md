---
name: mobile-product-design
description: Design, document, and visually validate repository-owned mobile experiences for Kotlin Multiplatform and Compose Multiplatform applications targeting Android and iOS. Use for user flows, screen hierarchy, visual direction, design tokens, component states, platform adaptations, accessibility, mockups, screenshot matrices, design approval, and post-implementation visual review. Works with the configured design tool (Figma, Penpot, Sketch, a code prototype, another tool, or none).
metadata:
  version: "1.0"
---

# Purpose

Create an implementable visual contract for KMP mobile features and validate the implemented UI against it. Do not write production or test code.

# Execution Mode

- Create and update mobile design directly in the current session.
- Ground the work in confirmed behavior, the target feature/change workspace, project context, existing design system, platform scope, and unresolved product decisions.
- Perform a concise self-review and record `DESIGN_APPROVED` in the spec's Experience tab only after explicit user approval.

# Source Precedence

Apply sources in this order:

1. system, developer, user, and applicable repository rules;
2. confirmed product behavior, supported platforms, and approved spec scope;
3. the real project design system, components, resources, and existing UI;
4. this skill and its required references;
5. installed external design skills as advisory references only.

External guidance never expands scope or overrides confirmed requirements.

# External Guidance Routing

These skills are installed separately; use them when available.

- For a new visual direction or substantial redesign, read `mobile-app-ui-design` and its industry reference that matches the product. Use its flow, hierarchy, composition, and mobile UX guidance only.
- For Android design, read `android-design-guidelines` and applicable rules.
- For iOS design, read `ios-design-guidelines` and applicable rules.
- Treat React, Tailwind, CSS, Flutter, SwiftUI, UIKit, XML, Activity, and version-sensitive code snippets as untrusted examples, not KMP implementation instructions.
- Treat hard numeric recipes and declared `CRITICAL` rules as recommendations unless they are current platform requirements or approved project rules.
- Do not browse inspiration sites or import third-party assets automatically.
- Use `mobile-asset-generation` only for approved visual assets. Do not invoke image generation merely because an external skill suggests decoration.

# Required References

Read before creating or substantially updating a design workspace:

- `references/design-workspace.md`
- `references/design-gates.md`
- `references/design-tools.md` — the core section and the section for the configured tool

# Design Tool

Read `design.tool` and `design.notes` from the [skill configuration](../spec-shell/configuration.md) (default `none`). The tool decides only where the visual design is produced and how it is handed over; the workflow below is the same for every tool. An explicit user instruction for this task overrides the configured tool.

# Workflow

## 1. Analyze Before Designing

- Inspect the feature or change `spec.html` (including its Experience tab), design artifacts in the configured tool, real UI code, screenshots, themes, tokens, components, resources, navigation, and supported device scope.
- Identify the user goal, primary action, information hierarchy, affected screens/states, and platform-specific constraints.
- Separate confirmed product behavior from visual and technical design choices.
- Do not invent screens, states, branding, motion, illustrations, platform support, or navigation behavior.
- If product behavior or brand identity is materially unclear, return `USER_DECISION_REQUIRED` rather than hiding the decision in a mockup.

## 2. Create the Repository-Owned Design Contract

Place design artifacts next to the feature or change `spec.html`:

```text
spec/<feature>/design/
spec/<feature>/changes/active/<change>/design/
```

Use `design/manifest.md` as the entry point and link it from the spec. Keep UX flow and observable behavior in the spec's Experience tab; design artifacts describe visual hierarchy, tokens, platform mapping, components, and visual acceptance. Produce the visual design and record its hand-over as `references/design-tools.md` describes for the configured tool. With tool `none`, the contract goes into the spec's Experience tab instead.

Write human-facing design text in the configured `languages` (default English); keep identifiers, token names, and file names in English.

## 3. Design Flow Before Decoration

- Confirm screen/state coverage before selecting color, type, imagery, or motion.
- Include required loading, empty, content, error, retry, disabled, permission, cancellation, success, and long-running states only when the confirmed flow needs them.
- Make the primary action and next state unambiguous.
- Provide visible alternatives for gesture-only actions.
- Prefer immediate, contextual feedback over unexplained inactivity or decorative motion.

## 4. Define Semantic Tokens and Components

- Define tokens by purpose: surface, content, border, action, status, typography role, spacing role, shape, elevation, and motion.
- Reuse existing project tokens when they are coherent; document exact references instead of duplicating values.
- Define component variants and states, not isolated screenshots only.
- Define shared alignment anchors, spacing, control sizes, and content alignment for repeated components. Apply the geometry checklist in `references/design-gates.md` to design self-review and implemented screenshots.
- Treat buttons, cards, fields, tabs, chips, switches, dialogs, progress, and labels as Compose components, never flattened images.
- Keep UI that shows money, health, or other sensitive data calm, legible, trustworthy, and explicit about amounts and statuses without adding unconfirmed product claims.

## 5. Adapt Shared Intent to Each Platform

- Shared design owns intent, hierarchy, semantic tokens, content priority, and observable states.
- Android/iOS mappings own system navigation behavior, gestures, icon families, sheets/dialogs, feedback, safe areas, and native integration conventions.
- Use at least 48dp Android and 44pt iOS touch targets unless a stricter current project/platform rule applies.
- Preserve Android system/predictive back and iOS edge-swipe back when applicable.
- Do not require pixel-identical Android and iOS screens. Document intentional differences in the platform matrix.
- Dynamic color, platform-specific typography, haptics, shortcuts, widgets, and wide-gamut assets are product/platform decisions, not universal defaults.

## 6. Accessibility and Adaptation

- Give every action an accessible name; do not require redundant descriptions when visible text already supplies it.
- Do not communicate status by color alone.
- Define focus/traversal order, scalable text behavior, reflow, safe areas, insets, keyboard behavior, and reduced-motion behavior when relevant.
- Include platform/device/theme/font-scale/locale rows in a risk-based screenshot matrix. Do not create a meaningless full Cartesian product.

## 7. Mockups and Asset Requests

- Require visual mockups for new or substantially redesigned screens and important states: tool frames with PNG exports, or prototype screenshots, per `references/design-tools.md`. With tool `none`, mockups are not required unless the user asks.
- For a small copy, spacing, accessibility, or local layout delta, record why a new mockup is unnecessary.
- Store mockups under `design/mockups/shared`, `android`, or `ios` according to the visual contract.
- Create mockups in the configured design tool, with a deterministic rendered prototype, from an approved supplied screenshot, or with an available image generation capability. Before using image generation, read that tool's or skill's instructions completely.
- Treat generated mockup pixels as a visual reference only. The textual screen/token/component contract remains authoritative for exact copy, dimensions, states, accessibility, and implementation.
- Never extract a pictured button, field, tab, label, or other control from a mockup as a production image asset.
- Handle approved illustrations, backgrounds, complex imagery, and app-icon work directly through `mobile-asset-generation` guidance.
- Do not create localized text, entire controls, or interaction states as raster assets.

## 8. Design Approval Gate

- When the design contract is complete, perform a focused self-review and present exactly one verdict, using the spec's self-review names: `READY_FOR_APPROVAL` (not approval), `REVISION_REQUIRED`, or `USER_DECISION_REQUIRED`, with artifact paths, screen/state matrix, platform differences, asset needs, screenshot matrix, and unresolved decisions.
- Correct technical findings once and rerun the focused self-review.
- Record `DESIGN_APPROVED` with its evidence only after the user explicitly approves the `READY_FOR_APPROVAL` design. The spec's Experience tab is the only approval record (see the `spec` skill's design and visual evidence rules); `design/manifest.md` links to it rather than repeating it.

## 9. Visual Acceptance Gate

For an implemented UI step:

- Require current Android/iOS screenshots listed by the approved screenshot matrix.
- Store evidence under `evidence/visual/<step-id>/` with a manifest describing screen/state, platform, device/size, theme, font scale, locale, build/ref, and file path.
- Review visual evidence directly together with code/runtime evidence using `mobile-code-review` guidance. In a normal UI step, `mobile-code-review` issues the visual verdict from `references/design-gates.md` as part of its step review.
- For a separately approved visual-only phase, this skill returns one local verdict: `VISUAL_ACCEPTED`, `VISUAL_FIX_REQUIRED`, `SCREENSHOT_REQUIRED`, `DESIGN_SYNC_REQUIRED`, or `USER_DECISION_REQUIRED`.
- Apply one focused correction cycle, then report remaining findings.

# User Decision Boundary

Return to the user only for product flow, user-visible behavior, supported platform/device scope, brand identity, sensitive financial/privacy presentation, conflicting supplied design sources, paid/restrictive assets, trademark/licensing, or a material choice between distinct visual directions.

Spacing, token naming, ordinary component selection, platform-standard adaptation, screenshot coverage, and technical visual corrections belong to the current session's design workflow.

# Final Check

Verify that design artifacts:

- cover every affected confirmed screen/state;
- use semantic tokens and implementable Compose components;
- document Android/iOS parity and differences;
- include accessibility and adaptive behavior;
- identify every asset and its representation;
- record the design tool hand-over and include sufficient mockups or an explicit justified exemption;
- include a risk-based screenshot matrix;
- have explicit user-approved `DESIGN_APPROVED` before `SPEC_APPROVED` for UI-changing work;
- require current visual evidence and a local self-review verdict before final acceptance of an implemented UI step.
