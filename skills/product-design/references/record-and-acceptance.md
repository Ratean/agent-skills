# Design Record And Visual Acceptance

## Design Record

The design lives in the design tool. The repository keeps one short file that says where it is and what a picture cannot show. Do not describe in prose what the design already shows.

For work with a specification, keep it beside `spec.html`, in `spec/<feature>/design/manifest.md` or `spec/<feature>/changes/active/<change>/design/manifest.md`, and link it from the Experience tab. Without a design tool (`none`), put the same content into the Experience tab.

```md
# Design: <feature or change>

- Design: <link>, reviewed <date or version>
- Kind: new | change; task | reading | persuasion
- Chosen direction: <name>. Rejected: <name, reason>

## Screens
| Screen or route | State | Platform or width | Location in the design |

## Decisions
<Only what is not visible: behavior between states, focus and reading order, content limits, motion purpose, platform differences>

## System changes
<New or changed tokens and components with the reason, or "none">

## Assets
<Link to each asset record, or "none">

## Evidence to capture
| Screen or route | State | Platform or width | Theme, text size, locale | What it proves |

## Status
<Self-review verdict, open questions, link to the DESIGN_APPROVED record>
```

- Aim for one or two screens of text. If a section grows, the design is missing a frame.
- The approved design is the source for layout and styling. The specification is the source for exact copy, behavior, and acceptance. If they disagree, resolve it before approval.
- The Experience tab is the only record of `DESIGN_APPROVED`; the manifest links to it.
- Save images in the repository only when the design cannot be linked or read later. Never turn a pictured control or text into a production image.
- Keep illustrations, icons, and other produced assets with the project's asset skill, such as `web-asset-generation` or `mobile-asset-generation`.
- Older design folders with `direction.md`, `tokens.md`, `components.md`, or `screens/` stay valid. Read them; do not convert them unless asked.

## DESIGN.md

One file per application, at its root, describes the visual system for every future change. A feature's record lists only its differences from it.

- Extract it from the code and the running app: colors by role, type, spacing, shape, elevation, motion, main components, and rules to follow or avoid. Record what is there, and list inconsistencies for the user instead of silently fixing them.
- Give exact values and token names, and one sentence of reason for each rule. Keep it short enough to read before every UI task.
- If the project has no format, use the open [DESIGN.md format](https://github.com/google-labs-code/design.md): token values in the front matter, then sections in its order. It is still an alpha version; when its linter is available, use it.
- When tokens already live in code, code stays the source of values. Reference token names, and copy values only where the format needs them.
- Make sure agents read it: propose one line in the project's `AGENTS.md`, such as "Read DESIGN.md before changing UI".
- Creating or changing it needs the user's approval. Apply an approved feature's system changes to it together with the implementation.

## Visual Acceptance

Review the implemented UI, never the source alone.

1. Capture each row of the evidence table from the build under review. A capture from an earlier build of the same work is still current when no later change affects its screen, state, or configuration; record the build it came from. When unsure, capture again. Store screenshots in `evidence/visual/<step-id>/` beside `spec.html`, with a `manifest.md` naming the screen, state, platform or width, configuration, build, file, and matching design location for each row.
2. Compare each screenshot with the approved design, then go through the [review checklist](craft.md#review-checklist).
3. Try the flow: keyboard or gestures, focus or reading order, the main action, one error, and one recovery. Screenshots do not prove behavior.
4. Give exactly one verdict:

- `VISUAL_ACCEPTED`: all required current evidence matches the approved design and its recorded exceptions;
- `VISUAL_FIX_REQUIRED`: the implementation has visual or state defects;
- `SCREENSHOT_REQUIRED`: evidence is missing, stale, unreadable, or shows the wrong state;
- `DESIGN_SYNC_REQUIRED`: the implementation may be fine but differs from the approved design. Update the design, get `DESIGN_APPROVED` again, then repeat the review;
- `USER_DECISION_REQUIRED`: resolving the difference changes behavior, scope, brand, platforms, or sensitive content.

In a normal UI step the review skill (`web-code-review` or `mobile-code-review`) gives this verdict as part of its step review. For a separate visual-only review, give it here. Fix findings in one focused pass, capture the affected rows again, and report what remains.
