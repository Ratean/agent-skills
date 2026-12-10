# Mobile Design Gates

# Design Approval Input

Review the confirmed product/experience source, real project design system, full design workspace, platform scope, asset briefs, mockups, and screenshot matrix directly in the current session, then present material decisions to the user.

# Design Verdicts

Before presenting the design for approval, apply the geometry checklist below to the affected mockups, design-tool frames, or prototype screenshots. Repeat it against current implementation screenshots during visual acceptance.

End the design self-review with exactly one verdict, using the spec's self-review names:

- `READY_FOR_APPROVAL`: the visual contract is complete, implementable, accessible, platform-aware, consistent with confirmed behavior, and has sufficient visual acceptance evidence requirements; it is ready for the user's decision, not approval;
- `REVISION_REQUIRED`: technical visual gaps can be fixed without changing product behavior or scope;
- `USER_DECISION_REQUIRED`: approval requires product flow, user-visible behavior, supported platform/device scope, brand identity, sensitive presentation, conflicting supplied sources, or licensing decisions.

Record `DESIGN_APPROVED` only after the user explicitly approves a `READY_FOR_APPROVAL` design. The spec's Experience tab is the only approval record; `design/manifest.md` links to it.

The current session must not choose between materially different brand/product directions on behalf of the user.

# Spec Gate Dependency

For UI-changing work, do not record user-approved `SPEC_APPROVED` until the spec's Experience tab records user-approved `DESIGN_APPROVED` and UI-step DoD requires current screenshot evidence plus a local visual self-review verdict.

# Visual Review Input

In a normal UI step, `mobile-code-review` performs this review as part of its step review and issues one of the visual verdicts below; a separately approved visual-only phase uses the same verdicts through `mobile-product-design`. Review the `DESIGN_APPROVED` workspace, approved step, complete screenshot manifest, images, exact build/ref, and approved platform differences directly in the current session.

# Geometry Checklist

- Align related elements to explicit container edges, grid columns, or text baselines. Center content within controls where the component calls for it; preserve intentional start alignment in text and forms rather than centering the entire screen indiscriminately.
- Give buttons and fields of the same variant consistent heights, padding, icon sizes, and icon-to-label gaps. Align adjacent actions on a common row/edge; align repeated action areas across comparable cards or list items so varying text lengths do not scatter buttons vertically.
- Check horizontal and vertical centering of icon-only controls and icon/label groups, including optical balance. Respect documented platform differences and component variants.
- Use consistent spacing tokens, section margins, and repeated gaps. Keep visible control geometry and touch targets consistent with the platform contract.
- Check long labels, multiline content, font scaling, localization, loading indicators, validation messages, and keyboard/inset changes. Use explicit reflow or stacking rules where needed; preserve readable text without clipping, overlap, or unintended jumps in control position/size.
- Inspect all risk-based device/platform rows. Record intentional exceptions in the design contract; inconsistent alignment or control geometry is a defect, not an implicit exception. Report the affected screen/state, element group, mismatch, and evidence; unresolved defects require `REVISION_REQUIRED` for design or `VISUAL_FIX_REQUIRED` for implementation.

# Visual Verdicts

- `VISUAL_ACCEPTED`: all required current screenshots match the approved visual contract and allowed platform differences;
- `VISUAL_FIX_REQUIRED`: implementation has clipping, overlap, hierarchy, spacing, type, theme, state, component, or platform visual defects;
- `SCREENSHOT_REQUIRED`: evidence is missing, stale, unreadable, or captured in the wrong configuration/state;
- `DESIGN_SYNC_REQUIRED`: implementation may be acceptable but differs from the approved visual contract; update design, repeat `DESIGN_APPROVED`, then repeat visual review;
- `USER_DECISION_REQUIRED`: resolving the mismatch changes product behavior, scope, brand identity, supported platforms, or sensitive UX.

Visual review does not replace semantics, TalkBack/VoiceOver, interaction, or code review. Those remain mandatory technical validation surfaces.
