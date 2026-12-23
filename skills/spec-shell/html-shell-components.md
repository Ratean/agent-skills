# HTML Shell Components

Use this reference to write the content script of a `spec.html` or `ticket.html`. The shell exposes every component on the global `ui`. Take the ones the document uses, declare the data and one function per tab, and end with one `mount(...)`:

```js
"use strict";

const { L, p, block, table, refs, mount } = ui;
```

Components are the script's only route to the page. `html_shell.py check` reports direct use of `document`, `window`, network and timer globals, and element members such as `style`, `classList`, `innerHTML`, or `setAttribute`. A destructured name shares the scope with the document's own constants, so name data differently, for example `paths` beside the `files` component.

Text is a plain string for language-neutral literals such as identifiers, paths, and status codes, or `L({ en: "...", de: "..." })` for prose, with one entry per document language (`<html data-languages>`, set from the configuration). `check` reports prose that misses a document language. Documents in exactly Russian and English may still use the older form `L(ru, en)`. Content is a string, an `L` value, a component result, or an array of these.

## Page

- `mount({ id, status, title, summary, family, meta, pages, footer })` builds the page once. `family` is an optional label next to the document kind in the header, such as `"Backend"` or `"Web · Mobile"`. `title` and `summary` are `L` values, `status` is an optional `pill`, `meta` is `[[label, value], ...]`, and `footer` is content. Each page is `{ id, tab, title, lead, render }`; `render()` returns the tab's `block` list, and the first page opens by default.
- `block(id, title, ...content)` is one section card. Its `id` is the link target and its title appears in the tab's section index.
- `taskPage({ sections, titles })` is the first page of a ticket. It renders the exact title and description from the `ticket-content` block with both copy actions. `sections` lists the section ids in order; `titles` maps a `REQ-*`, `TC-*`, or `AC-*` id to its `L` title when that title contains `: `.
- `data(id)` returns the parsed JSON of an inline data block, such as the grill record or a document content block.

## Text and Structure

- Inline: `strong(...content)`, `muted(...content)`, `code(value)`, `mono(value)` for ids, `pill(label, tone)` with tone `teal`, `amber`, or `blue`.
- Links to an id: `ref(id, label)` as an id chip, `link(id, label)` as a text link, `refs(...ids)` as a row of chips; `refs` accepts ids and arrays of ids.
- Paragraphs and headings: `p(...content)`, `subheading(title)`, `note(text, tone)` with tone `amber` for a warning.
- Lists: `list(entries)`, `ordered(entries)`, `pairs([[term, description], ...])`, `files([[path, note], ...])`, `timeline([[title, text], ...])`, `tags(...items)` for a row of pills and id chips.
- Layout: `split([title, ...content], [title, ...content])` for side-by-side columns, `group(...content)` for one table cell with several parts, `detail(id, title, ...content)` for a collapsible entry; pass `null` as the id when nothing links to it.
- `table(columns, rows, label)`: a row is an array of cells or `{ id, cells }` when the row is a link target; `label` names the table for assistive technology. On a phone, a table of three or more columns shows each row as a card with the column name above every cell, so give every column a short name.
- Code: `pre(text)`, `json(value, changes)`, `copySql(text)` with a copy action, `migration(id, fileName, sql)` for one named migration. `changes` is optional: `{ path: state }` with `state` from `new`, `changed`, `removed` and paths such as `reviewHistory`, `items[0].status` or `items[*].status`. A marked value highlights with all its nested lines; a `removed` field stays in `value` and renders struck through. `jsonDiff(before, after)` shows the current and the resulting JSON side by side and marks added, changed and removed fields itself.
- `questions([{ id, title, kind, answer, refs }, ...])` renders grill questions with their answers.
- `diagram([{ title, text, target, edge }, ...], caption)` is a one-row state strip; `target` links the node title to an id and `edge` labels the arrow to the next node.

## Contracts

- `contractCards(sectionId, entries)` returns the block with the card list and one selected contract. An entry is `{ id, title, method, path, body }`; omit `method` and `path` for a shared format card.
- Inside `body`: `contractExchange(title, ...content)` for the request, response, and error sections, or `contractExchange({ id, title }, ...content)` when other sections link to it; `contractVariant(title, open, ...content)` for one expandable example.
- A contract that changes an existing one shows each affected example as `jsonDiff(before, after)`: `before` is the payload the current code sends or accepts, `after` the payload after the change. A new contract keeps plain `json(value)`.
- `routeLine({ id, method, path }, showRef)` shows an operation outside its card, for example above a flow.

## Flow

`flowGraph(model, caption)` draws an interactive flow in a 944 px wide scene. The model is `{ id, name, height, nodes, edges }`.

- A node is `{ id, col, y, kind, title, hint, body, refs }`. `col` is 0, 1, or 2; a node is 244 × 76 px at `x = 22 + col * 328`. `kind` is `action`, `request`, `decision`, `success`, `failure`, or `retry`. `body` and `refs` fill the inspector.
- An edge is `[from, to, label, tone, corners, labelAt]`. An end is `node.side` with side `t`, `b`, `l`, or `r` and an optional pixel offset from the side's middle, as in `same.b-53`. `tone` is `failure` or `retry`; `corners` lists intermediate `[x, y]` points; `labelAt` overrides the label position.

## Database

`erdExplorer({ id, title, caption, width, height, selected, fieldRefs, tables, relations })` draws the schema with its inspector. `selected` is the id shown first; `fieldRefs` are the ids every field links to by default.

- A table is `{ id, name, status, tone, state, x, y, width, about, constraints, refs, fields }`. A field is `[column, type, keys, about, refs, state]` with keys from `PK`, `FK`, `UQ`; pass `undefined` for `refs` to keep the default links. Its link target is `TABLE-ID.column`. The header is 47 px high and each field row 30 px.
- `state` is the change the scope makes: `new`, `changed`, or `removed`. `html_shell.py check` enforces it for tables written as literals in the content script. The diagram colors and marks it, adds it to the legend and inspector, and fades every item without a state as unchanged context. Mark a changed table and each of its changed fields; a new or removed table needs no per-field state.
- A relation is `{ id, pairs, line, ends, name, title, summary, about, refs, state, label, labelAt }`. `pairs` lists `[oneSideField, manySideField]` targets. `line` is the `[x, y]` polyline from the "one" end to the "many" end, drawn with a tick at the first end and a crow's foot at the last; `ends` are the two cardinality labels, such as `["1", "0..N"]`. `label` replaces the default `FK` chip text and `labelAt` its position.
