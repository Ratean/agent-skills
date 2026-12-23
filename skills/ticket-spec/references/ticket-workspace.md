# Ticket Workspace

Use this reference for full standalone tasks, Epics, children, and existing-workspace migration. Explicit quick mode stays fileless.

## Layout and Ownership

For each full item, use only these files:

```text
spec/tickets/<ticket-slug>/
  ticket.html
  requirements-grill.md
  workflow-state.md
```

An Epic uses the same layout at `spec/tickets/<epic-slug>/`. Each child uses the same three files under `tasks/<child-slug>/`. A standalone item belongs to its target repository; a cross-repository item or Epic has one confirmed owner repository. All Epic children stay under that owner while retaining their own target repositories and applicable domain profiles.

`ticket.html` is the only ticket deliverable. Put applicable requirements, architecture, changed contracts and models, tests, acceptance, traceability, and the approved Epic dependency map in this HTML. Do not generate separate Markdown for any of these or for any publication language. The two Markdown files are local working records, not deliverables.

During an open requirements gate, write only `requirements-grill.md`. Do not create or update the HTML or workflow state until the relevant requirements and test cases are confirmed.

## Private Records

### Requirements Grill

Follow the [shared ledger protocol](../../spec-shell/requirements-grill-ledger.md). Each item has one `requirements-grill.md`. Persist the pending question before asking and the faithful answer before advancing.

After exact content approval, mark the cycle migrated and archive it as a dated, immutable section in the same file. Reopening starts a new active cycle in that file; retain issued IDs and the evidence invalidating older approvals. Do not create an archive directory or separate Markdown per cycle. On resume, read the active cycle and linked evidence only.

### Workflow State

Keep `workflow-state.md` outside the HTML, written in the first configured language. Record:

- Workspace ownership, target repositories and profiles, parent, remote identity, and comparable remote baseline (including version token when available). Before the first gate passes, capture new baseline evidence in the grill instead.
- Current revision, HTML hash, the payload hash of every language, and the internal self-review verdict (`READY`, `REVISION_REQUIRED`, or `USER_DECISION_REQUIRED`). Record the verified revision and check results, not a public status badge.
- For each language, exact-content approval, covered revision and payload hash, actual user answer and date or message reference. Save the exact pending question and scope before asking.
- Publication permission, selected language and payload hash, destination, operation, relation and field scope, actual answer, and permission state. Keep attempt time, outcome, remote key/URL, verified fields, and any completed/remaining operations.
- Superseded approvals, consumed permissions, and prior attempts as history. Retain identity across revisions. Never infer a missing approval from readiness, an archived interview, or an existing tracker key.

Record material changes and approval invalidation as soon as they are known: in the ledger while the gate is open, then in workflow state after confirmation. A change to confirmed content increments the revision. Presentation-only changes require a fresh HTML check and artifact hash but do not invalidate existing exact-content approval when the approved semantics and payload are unchanged. Follow the [publication protocol](publication.md) before any remote write.

### Sharing Boundary

Project confirmed outcomes as requirements, decisions, tests, and acceptance. Keep the private Markdown files, their active and archived contents, interview IDs and links, approval evidence, raw baselines, and all service states out of ticket HTML (including comments, hidden markup, scripts and data), clipboard, tracker bodies, comments, attachments, links, and shared bundles or commits. Apply this rule even to separately authorized remote fields or attachments. Do not link a state-bearing file or a feature spec that exposes a private ledger; cite shareable code, contracts, evidence, or exact public item links instead. This does not remove business states such as an API's `READY` response value.

## HTML Review Format

Follow the [mandatory HTML shell rules](../../spec-shell/html-review-shell.md) with the `ticket` variant: `python3 <spec-shell>/scripts/html_shell.py apply ticket <ticket.html>`. Brand and languages come from the [configuration](../../spec-shell/configuration.md); never pick a brand the configuration does not name. The [example](../../spec-shell/examples/ticket-spec-example.html) shows the components in use.

Fill the content script and the `ticket-content` block with the confirmed shareable content and applicable tabs. Update a conforming `ticket.html` in place. The example illustrates components; requirements come only from the confirmed grill.

The document must read comfortably on a phone as well as on a desktop. The shell provides the phone layout; keep content fit for it with short table cells and column names, and do not put a layout into a table.

Put the task description first. Include only applicable detail tabs: a flow with real outcomes and branches; changed contracts; affected data, using the [task-wide database overview](../../spec-shell/artifacts-and-traceability.md#html-database-overview) for relational changes; automated tests and acceptance. Keep meaningful confirmed exclusions and required unchanged dependencies where they explain the task. Remove empty or unaffected sections, placeholders, no-change rows, demo labels, and service metadata. Omit implementation steps, substeps, open questions, and manual test cases.

## Exact Title and Description

Store one inert `<script type="application/json" id="ticket-content">` data block in `ticket.html`. Its UTF-8 JSON object has exactly one key per configured language, the BCP 47 code from the configuration (`en`, `de`, `pt-BR`); each value has exactly `title` and `description` strings. Titles are single-line. Descriptions are the exact publication-ready text, with Markdown syntax inside the string where useful. Serialize the JSON and escape literal `<` as `\u003c` in the script block. Do not put private data or an alternate editorial copy in it.

Make `taskPage(...)` the first page: the shell renders the visible title and task description from those strings as text, and both copy actions return the exact selected strings. Its reader formats `## ` section headings, paragraphs, and flat `- ` lists and shows any other Markdown as plain text; keep the same sections, paragraphs, and list items in every language so each part pairs with its translations. Supplemental tabs may explain the same content with diagrams, examples, SQL, or structured test cases; they must not introduce an obligation absent from the self-contained task description.

Use `python3 <ticket-spec>/scripts/read_ticket.py <path-to-ticket.html> --languages <codes>` (`<ticket-spec>` is this skill's directory; `<codes>` the configured languages, comma-separated) to validate the block and compute the HTML and language payload SHA-256 hashes without opening or executing the document. Add `--language <code>` to read the exact title and description for that language. The language variants are views of one item, not several publications or separate files.

## Complete Content Without Filler

Each language stands on its own for the executor. Include only sections with concrete implementation-relevant content:

- The problem, necessary verified context, target and preserved behavior, scope and exclusions, and all confirmed requirements, including applicable errors, security, observability, compatibility, rollout, and dependencies.
- Material technical decisions and technologies, affected implementation surfaces, and complete relevant definitions of changed APIs, events, configuration, integrations, data models, and states. Do not list an unaffected interface or database just to say it is unchanged.
- Automated `TC-*` with precondition, trigger, expected observable result, verification seam and test placement/evidence. Keep non-automatable conditions in requirements or acceptance, not as test cases. Include applicable acceptance/DoD and compact requirement-to-case traceability.
- The approved Epic task map, real dependencies, and completion conditions when drafting an Epic. Use stable task IDs, outcomes and approved public links, not publication progress or workspace state. Repeat the complete relevant definitions in every child rather than requiring access to the Epic or chat.
- Verified evidence links where they help the executor and satisfy the sharing boundary.

Follow [shared artifacts and traceability](../../spec-shell/artifacts-and-traceability.md). Keep existing `REQ-*`, `INV-*`, `ADR-*`, contract/model IDs, `TC-*`, and `AC-*` stable. Retain machine-readable examples, identifiers, paths, numeric limits, and semantics across languages. Never copy the internal interview or a full private traceability table to provide provenance.

## Epic Changes

A proposed split needs explicit approval of decomposition. Global understanding covers the Epic only; each child independently confirms requirements and tests, self-reviews, and receives its own content approval and publication permission.

When a child exposes a changed global decision, stop affected work and record the delta and invalidated approvals in the Epic grill. Confirm the Epic decision first, then reopen affected children's grills for their own scope. After each gate passes, synchronize its HTML, update revision and readiness, and obtain renewed affected approvals. Do not reopen unaffected items or synchronize published tracker items without permission for those updates.

## Self-Review and Existing Workspaces

- Run the shell checks from the Self-Review section of the [shell rules](../../spec-shell/html-review-shell.md) with the `ticket` variant. Verify every configured language and both themes, navigation, and applicable flow/ERD interactions, including branches, relationships, and the inspector. Check that the overall ERD and consolidated SQL cover the confirmed task across all detail tabs.
- Validate complete confirmed content and the sharing boundary in source and rendered outputs. In every language compare the rendered task title/body and both copy results to the extracted canonical strings (only presentation formatting can differ in the rendering).
- Record the reviewed HTML hash and every language hash in private workflow state. A mismatch, unexpected section, or private record in a public surface blocks readiness.
- Older Markdown ticket workspaces are read-only migration inputs. Before writing or publishing an existing item, consolidate it to `ticket.html` and the two private records. Preserve confirmed decisions, stable IDs, remote baselines and identity, old approval and publication evidence, and interview history. Do not regenerate or rely on old per-language publication files for current approval. Retire old paths only within the authorized migration; do not delete evidence in unrelated workspaces or infer fresh content approval from old file hashes.
