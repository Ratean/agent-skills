# Web

Read together with [craft.md](craft.md).

## Adaptation

- Decide what changes structurally at each layout: what collapses, moves, stacks, or becomes a separate view. Do not merely shrink the desktop layout.
- Set breakpoints where the content breaks, not at device names. Prefer container-based rules for components used in several places.
- Keep every critical action reachable at every width. No page-level horizontal scroll at 320 CSS pixels, except for content that needs two dimensions, such as a data table, map, or canvas.
- Decide for wide screens too: maximum text width, and what the extra space is for.
- Tables: decide which columns stay, how the rest is reached, and what stays fixed while scrolling.

## Input And Accessibility

Target WCAG 2.2 AA unless the project sets another level.

- Every action works with the keyboard in a logical order, with visible focus that sticky headers and overlays do not hide.
- Define where focus goes when a dialog, menu, or panel opens and closes, and after an item is deleted. Escape closes what is temporary.
- Follow the WAI-ARIA Authoring Practices for custom widgets, and prefer native elements.
- Pointer targets are at least 24 by 24 CSS pixels, and larger for touch. Hover never holds the only path to information or an action. Dragging has a non-drag alternative.
- Labels stay visible while typing; a placeholder is not a label. Validation does not interrupt typing.
- The layout survives 200% text size and 400% zoom.

## Platform Details

- Decide what the URL holds: filters, tabs, selection, and open items that people reload, share, or return to with Back.
- Cover slow network, session expiry, and unsaved changes when the flow has them.
- Respect the color scheme, reduced motion, and forced colors where the product supports them.
- Reserve space for images, ads, and late content.

## Rendered Evidence

- Check the narrowest supported width, a common laptop width, and a wide screen, plus any width where the layout switches.
- Add a row for each state, theme, or browser only when it can fail on its own.
- Wait for fonts, images, data, and animation to settle. Check the console and failed requests.
- For canvas, WebGL, or media, confirm that the content is drawn, not blank.
