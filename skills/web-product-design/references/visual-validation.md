# Web Visual Validation

## Evidence Matrix

Choose rows by risk. Typical dimensions:

- wide desktop, constrained desktop, and narrow/mobile width;
- default, loading, empty, error, overflow, selected/open, and permission states;
- light/dark/high-contrast theme when supported;
- default and reduced motion;
- browser-specific rows only where behavior depends on browser APIs or rendering.

Do not capture redundant screenshots. Every row must prove a distinct contract.

## Capture Requirements

- Use the real app and production component path, not a detached mockup.
- Record exact route, viewport, state/setup, browser/runtime, build/ref, and image path.
- Wait for fonts, images, queries, animations, and canvas rendering to settle.
- Check browser console and failed network requests for regressions.
- For canvas/WebGL/media, confirm nonblank pixels and expected framing.
- Keep overlays, popovers, focus, drag, and responsive states visible when they are the contract under review.

## Review Checklist

Apply this checklist to mockups, design-tool frames, or prototype screenshots before design approval and to current browser screenshots before visual acceptance.

- hierarchy, spacing, alignment, clipping, overlap, density, and content fit;
- token/component reuse and consistency with repository visual standards;
- long text, localization, empty values, and dynamic data;
- hover, focus, pressed, disabled, loading, error, open, selected, and drag states;
- keyboard order, visible focus, semantics, contrast, zoom, text scaling, and reduced motion;
- viewport transitions and absence of hidden critical actions;
- motion continuity, interruption, and no layout-shifting animation;
- browser console/network cleanliness for the validated flow.

## Geometry Checklist

- Align related elements to explicit container edges, grid columns, or text baselines. Center content within controls where the component calls for it; preserve intentional start alignment in text, forms, and tables rather than centering everything.
- Give buttons and fields of the same variant consistent heights, padding, icon sizes, and icon-to-label gaps. Align adjacent actions on a common row/edge; align repeated action areas across comparable cards or list items so varying text lengths do not scatter buttons vertically.
- Check horizontal and vertical centering of icon-only controls and icon/label groups, including optical balance. Preserve justified differences between component variants.
- Use consistent spacing tokens, section margins, and repeated gaps. Keep grid tracks and action areas stable when text, icons, loading, or validation states change.
- Check long labels, multiline content, localization, zoom, text scaling, and validation messages. Define wrapping/stacking at constrained widths instead of forcing equal heights through clipping or overlap; intended reflow must preserve a clear alignment pattern.
- Inspect the risk-based viewport rows and transitions between layouts. Record intentional exceptions in the design contract; inconsistent alignment or control geometry is a defect, not an implicit exception. Report the affected route/state/viewport, element group, mismatch, and evidence; unresolved defects require `REVISION_REQUIRED` for design or `VISUAL_FIX_REQUIRED` for implementation.

Return findings with the exact evidence row and visible impact. Do not approve from intention or source code alone.
