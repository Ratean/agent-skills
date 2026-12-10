---
name: web-product-design
description: Design, document, and visually validate repository-owned responsive web experiences. Use for new or substantially changed web flows, screens, dashboards, editors, forms, navigation, design tokens, interaction states, accessibility behavior, responsive contracts, mockups, screenshot matrices, design approval, and post-implementation visual review. Works with the configured design tool (Figma, Penpot, Sketch, a code prototype, another tool, or none).
metadata:
  version: "1.0"
---

# Purpose

Produce an implementable visual and interaction contract grounded in the real web application and validate the implemented result with explicit, honestly labeled local evidence.

# Execution Mode

- Create, update, and validate web design directly in the current session.
- Perform a concise self-review and present material visual decisions to the user.
- Record `DESIGN_APPROVED` in the spec's Experience tab only after explicit user approval. Do not describe local self-review as independent approval.

# Required References

Read completely before substantial work:

- `references/web-design-workspace.md`
- `references/visual-validation.md`
- `references/design-tools.md` — the core section and the section for the configured tool

# Design Tool

Read `design.tool` and `design.notes` from the [skill configuration](../spec-shell/configuration.md) (default `none`). The tool decides only where the visual design is produced and how it is handed over; the workflow below is the same for every tool. An explicit user instruction for this task overrides the configured tool.

# Supporting Skills

Load only what the task needs:

- `frontend-design` for polished interface direction and implementation-aware visual decisions;
- `design-system-patterns` for tokens, themes, and shared component foundations;
- `interaction-design` for motion, feedback, dense workflows, and state transitions;
- `web-design-guidelines` for accessibility and interface review;
- `playwright` or another available browser automation tool for real-page evidence;
- `web-asset-generation` only for justified image/vector assets.

Project `AGENTS.md`, repository visual standards, and existing shared components remain authoritative.

# Core Rules

- Inspect the real product, existing UI, design tokens, shared components, CSS contracts, and supported runtime before proposing a direction.
- Reuse an established design pattern before creating a variant.
- Define shared alignment anchors, spacing, control sizes, and content alignment for repeated components. Apply the geometry checklist in `references/visual-validation.md` to design self-review and implemented screenshots.
- Define meaningful responsive behavior instead of merely shrinking desktop UI.
- Cover loading, empty, error, disabled, selected, hover, focus, pressed, drag, overflow, and recovery states when relevant.
- Make keyboard, focus, screen reader, contrast, reduced-motion, zoom, and text-scaling behavior explicit.
- Do not rasterize normal UI controls or localized text.
- Do not invent product scope or backend behavior.
- Write human-facing design text in the configured `languages` (default English); keep identifiers, token names, and file names in English.
- Technical design approval never overrides user or repository mutation approval.

# Design Workflow

## 1. Inspect The Product

- Read applicable `AGENTS.md`, visual standards, the feature or change `spec.html`, and current design artifacts in the configured tool.
- Open the real application at meaningful viewport sizes when available.
- Inventory reusable tokens, surfaces, controls, motion, layouts, icons, and content patterns.
- Record visual debt or inconsistencies that affect the requested flow; do not expand scope to unrelated redesign.

## 2. Define The Experience Contract

Document:

- hierarchy, information density, primary/secondary actions, and content priority;
- complete state and transition model;
- responsive layout rules and overflow behavior;
- keyboard/focus and assistive-technology behavior;
- motion purpose, duration category, reduced-motion fallback, and interruption behavior;
- component reuse, token use, and justified new variants;
- asset needs and provenance;
- browser screenshot matrix required for acceptance.

## 3. Produce Artifacts

Store repository artifacts in the `design/` workspace defined by `references/web-design-workspace.md`, and produce the visual design as `references/design-tools.md` describes for the configured tool.

- Use repository-native HTML/CSS/component prototypes when they best express the contract.
- Use bitmap mockups only when visual exploration is needed and label them as evidence, not implementation source.
- Keep exact copy, dynamic data, and accessibility semantics in the textual contract even when tool frames or mockups exist.

## 4. Run Design Approval

Review the complete design workspace and tool frames against confirmed product scope, current application evidence, and unresolved decisions after design production finishes.

End the self-review with exactly one verdict, using the spec's self-review names:

- `READY_FOR_APPROVAL`: the design passed self-review and is presented to the user; it is not approval;
- `REVISION_REQUIRED`;
- `USER_DECISION_REQUIRED`.

If revision is required, correct the design once and rerun the focused self-review. Record `DESIGN_APPROVED` only after the user explicitly approves the `READY_FOR_APPROVAL` design. The spec's Experience tab is the only approval record (see the `spec` skill's design and visual evidence rules); `design/manifest.md` links to it rather than repeating it. Do not proceed to `SPEC_APPROVED` for substantial UI changes without it.

# Visual Acceptance Workflow

After implementation:

1. Capture current browser evidence from the exact implementation ref using the approved matrix.
2. Store the screenshots under `evidence/visual/<step-id>/` beside `spec.html`, with a `manifest.md` recording viewport, route, state, theme, browser/runtime, build/ref, and artifact path for every row.
3. Review the complete evidence set directly in the current session using `web-code-review` and applicable visual guidance. In a normal UI step, `web-code-review` issues the visual verdict below as part of its step review; this skill returns it directly only for a separately approved visual-only phase.
4. Compare evidence against approved design, current shared patterns, responsive behavior, accessibility, and runtime reality.

Return exactly one self-review verdict:

- `VISUAL_ACCEPTED`;
- `VISUAL_FIX_REQUIRED`;
- `SCREENSHOT_REQUIRED`;
- `DESIGN_SYNC_REQUIRED`;
- `USER_DECISION_REQUIRED`.

Do not accept UI work from code inspection alone when the requested behavior can be rendered in a browser.

If visual fixes are required, apply one focused correction pass and rerun the relevant evidence locally. Report remaining findings.

# Final Check

Confirm that design artifacts are implementation-ready, use existing patterns, cover meaningful states and viewports, define accessibility and motion, include an evidence matrix, record the design tool hand-over, have explicit user approval, and stay inside confirmed scope.
