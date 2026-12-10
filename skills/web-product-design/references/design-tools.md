# Design Tools

`design.tool` in the [skill configuration](../../spec-shell/configuration.md) selects where the visual design lives: `figma`, `penpot`, `sketch`, `code`, `other`, or `none`. `design.notes` holds file links and team conventions; read it first. The design workflow, states, accessibility rules, approval, and visual acceptance do not change with the tool.

## Core Rules For Every Tool

- Use the tool's own integration (an MCP server, plugin, or CLI) only if one is available to the current agent. Without one, ask the user for the file link and exports (PNG or SVG) of the listed frames, or work from exports or screenshots they place in `design/mockups/`.
- Never fabricate file links, node ids, exports, or screenshots. Never mark a design ready that you could not inspect.
- Reuse the project's existing design file, libraries, and tokens before creating new ones.
- Record in `design/manifest.md`: tool, source location, the exact frame or route for every affected route/state/viewport row, export paths, and the version or date reviewed.
- The approved tool frames are the visual source of truth for layout and styling. The workspace's textual contract stays authoritative for exact copy, states, semantics, and acceptance criteria.
- Map tool components, styles, and variables to repository components and tokens. Flag detached styles or raw values that have no repository token.
- If required access is missing, report the blocker and request access or user-provided exports; do not continue as if the design existed.

## figma

- Reuse the project's existing Figma file and its libraries and variables when applicable.
- Record the file link and exact frame or node links for every affected route, state, and responsive variant in `design/manifest.md`, and link the manifest from the spec.
- With a Figma integration connected, read design context, variables, and screenshots through it, and create or update frames with it when asked to produce the design. Without one, request the links and frame exports.
- Repository contracts, bitmap exports, and HTML/component prototypes supplement the Figma design; they do not replace it.

## penpot

- Work in the project's Penpot file; record the instance URL, file, page, and board links per row.
- Map Penpot components and shared libraries to repository components and tokens.
- Use a Penpot integration if one is available; otherwise request board exports (SVG or PNG).

## sketch

- Work in the project's Sketch document or workspace; record document, page, and artboard names or links per row.
- Map symbols and library styles to repository components and tokens.
- Export artboards through an available Sketch integration or the `sketchtool` CLI when installed; otherwise request exports from the user.

## code

- The design is a runnable prototype in the repository built from real shared components and tokens, such as a component story or a prototype route.
- Record the prototype path, run command, and the route or story for every row; capture screenshots for the matrix with browser automation.
- Place the prototype under `design/` beside `spec.html` (for example `design/prototype/`) when the project can run it from there. Otherwise ask the user to approve a repository location before creating it, and record that location in `design/manifest.md`.
- Keep prototypes out of production bundles, routes, and release builds. Prototype code is not production code; implementation still goes through `web-development`.
- After implementation, record in `design/manifest.md` whether the prototype is kept or removed; removal deletes only the prototype files.

## other

Follow `design.notes` for the tool name, file location, and export format, and apply the core rules. If the notes do not say where the design lives, ask the user.

## none

- No visual design step. Write the experience contract from `web-design-workspace.md` into the spec's Experience tab instead of a separate design workspace.
- User approval of that section is `DESIGN_APPROVED`; record it there.
- Create mockups only when the user asks for one for this task.
- Visual acceptance still applies: compare implementation screenshots with the textual contract and repository visual standards.
