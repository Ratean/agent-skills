# Approved HTML Shell

Apply this to every `spec.html`, including a grill-only one that renders its ledger, and to a full `ticket.html` after requirements confirmation. The calling skill names the shell variant: `spec` or `ticket`. The document languages and the optional brand come from the [configuration](configuration.md); `apply` reads them, so a skill never passes them by hand. `python3 <spec-shell>/scripts/html_shell.py config <project-dir>` shows what applies to a project.

The third variant, `review`, is the code review report. The `code-review` skill builds that document with its own script from review data, so the authoring and self-review steps below do not apply to it.

A document has two layers. The **shell** is the page markup, the styles, and the runtime script that draws every visual component: the header with tabs and the language and theme switches, section cards, tables, contract cards, flow and database viewers, SQL blocks. `scripts/html_shell.py` owns the shell and keeps it byte-identical in every document. The document owns its `<title>`, its inline JSON data blocks, and one content script.

## Authoring

1. Stamp the shell with `python3 <spec-shell>/scripts/html_shell.py apply <variant> <document>`. It creates a missing document and re-stamps an existing one around its owned parts, so a ledger or another data block survives.
2. Set the `<title>`, add each data block as `<script type="application/json" id="...">` anywhere in the body (`apply` moves it into place), and write the content script from the [component reference](html-shell-components.md): the document's data, one function per applicable tab, and a final `mount(...)`. The example of the same variant under `<spec-shell>/examples/` shows every component in use; its content, tab count, and step count are illustration.
3. Give diagrams real geometry as data: nodes and edges for `flowGraph`, table positions and relation lines for `erdExplorer`.
4. Put every contract into one `contractCards` call, with a `contractVariant` for each real request and response variant and the applicable errors inside the same card.
5. When confirmed content needs a presentation the components do not provide, stop and ask for a shell change, naming the missing component.

## Self-Review

1. Run `python3 <spec-shell>/scripts/html_shell.py check <variant> <document>`. Readiness requires its confirmation that the document carries the approved shell. For a reported shell difference, run `apply` again; for a content-script finding, replace the direct page access with a component. The check also fails an ERD table without a `state` unless a relation links it to a marked table as context, and a `changed` table none of whose fields carries a `state`. Mark the change instead of removing the finding.
2. Open the document offline at a phone size (for example, 390 px) and at a regular and an ultrawide desktop size (for example, 1440 and 3440 px). In every document language and both themes, visit every tab and confirm it renders its content. On the phone size, also confirm that every tab can be reached and that the page itself does not scroll sideways; only a diagram may. When Contracts is present, check card selection, direct links, and variant expansion.
3. For each diagram viewer, check zoom in and out using buttons, trackpad pinch, and Command/Ctrl + wheel. Verify that the scale indicator updates, the rest of the page does not zoom, and ordinary scroll and drag still work. Distinguish simulated pinch events from a physical trackpad check.
4. Report unavailable checks; claim conformance only for what was verified.

## Showing the Document

A reader may follow the conversation from a phone, where a path or link to a local file does not open. So when a document is ready for the user's review, give them the file itself:

1. If the client can send a file or show an HTML preview in the conversation, send the HTML there, displayed inline when that is an option. Send it alone, without private companion files such as a ledger or workflow state.
2. Also link the local file and add the short summary the calling skill asks for.
3. If the client can do neither, say that the document opens only on the computer that holds it. Do not upload it to a hosting service or publish it as a page unless the user asks.

Send it when it becomes ready for review and again after each revision the user is asked to review, not after every intermediate edit.

## Shell Changes

The shell changes only in its source, `shell/shell.css` and `shell/shell.js`, as a separately approved change; a project's look changes through its brand pack instead. Afterwards run `apply` on the three examples in `examples/` with the variants `spec`, `ticket`, and `review` (with `--languages en,ru --brand none`, as they are written) and `python3 -m unittest test_html_shell` in `scripts/`; other documents take the new shell at their next `apply`.

A kind module holds the components and styles of one document kind and is stamped only into its variant: `shell/review.js` and `shell/review.css` draw the code review report. After changing them, also run `python3 -m unittest test_review_report` in the `code-review` skill's `scripts/`.

Every shell version keeps these approved properties:

- One sticky header row: identity on the left, all tabs beside it, the language and theme switches on the right. On a narrow screen the tabs move to a second row, which scrolls sideways and stays visible while the first row scrolls away.
- Comfortable reading on a phone: no sideways scrolling of the page, controls large enough for a finger, wrapped code, and tables of three or more columns shown as one labelled card per row.
- The full available width with the shell's gutters, without a centered reading-width limit.
- Diagram zoom by buttons, trackpad pinch, two-finger pinch on a touch screen, and Command/Ctrl + wheel. Over a diagram these inputs zoom the diagram while unmodified scrolling and drag-to-pan stay available.
