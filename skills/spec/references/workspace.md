# HTML Specification Workspace

Use this reference to route a workspace, store its grill, and draft, review, or migrate its `spec.html`.

## Workspace and Lifecycle

| Situation | Authoritative document |
| --- | --- |
| New feature | `spec/<feature-slug>/spec.html` |
| New change to an existing feature | `spec/<feature-slug>/changes/active/<change-slug>/spec.html` |
| Accepted, implemented change | `spec/<feature-slug>/changes/archive/<change-slug>/spec.html` |

- Maintain one HTML per workspace. Put the ledger, requirements, architecture, applicable contract/model entries, design gate, steps, verification, approvals, and progress inside that document. Do not generate companion Markdown, SQL, diagram, progress, or translation files for the spec. This does not restrict implementation files, existing repository evidence, the design companion's `design/` folder and screenshot evidence beside the document, or a `code` design prototype at a user-approved repository location (see [design and visual evidence](#design-and-visual-evidence)).
- Before the first implementation, a new feature's root HTML describes target behavior and is marked accordingly. Once implemented, the root documents current truth. Relate an active delta to a verified baseline and describe only what it adds, changes, removes, or must preserve. If the baseline is stale, synchronize it from evidence or record a prerequisite before finalizing the delta.
- When a complete active change is accepted and ready under its [convergence check](convergence.md#result), merge implemented semantics, including contract, model, experience, and platform deltas, into the root HTML. Keep root content current rather than copying the finished implementation plan, so completed changes leave no file inventories that drift from the repository. Archive the whole change with its ledger, revision, progress, design, evidence, and approvals. Repair moved links, never overwrite an existing archive, and add a compact root history entry only when useful.

## Durable Grill Ledger

Use the [shared interview](../../spec-shell/requirements-and-test-grill.md) and [ledger protocol](../../spec-shell/requirements-grill-ledger.md). The active ledger is the logical record in `spec.html#requirements-grill-record`, stored as structured, non-executable JSON. Keep one record for current state and archived interview cycles. Render the current understanding, questions, faithful answers, and normalized decisions from that record in the Grilling tab. Keep original quotations and confirmation snapshots intact; render translated presentation separately without changing evidence.

- Before the first material question, create or resume the record. If the HTML does not exist yet, create a grill-only HTML. While the gate is open, update only the ledger and its presentation; preserve all reviewed specification content, steps, and approval evidence. A reopened record blocks affected old approval.
- Follow write-before-asking and persist-before-continuing. Store the exact pending `Q-*` and ordered options, source facts, dependent requirements and test cases, current understanding, conflicts, and the same gates and statuses as the shared ledger. On resume, read only the current state, exact pending question, and linked records needed to advance.
- After requirements confirmation, draft the remaining sections in the same HTML. Map current ledger entries to final IDs and anchors, or record a justified non-applicable relation in the ledger. Keep superseded answers as history, not as current rules.
- Only after recording final `SPEC_APPROVED`, mark that ledger cycle `MIGRATED` and archive it inside the same HTML. Preserve evidence, anchors, and the highest issued IDs. New material decisions reopen or start an active cycle under the shared protocol; they do not overwrite an archived cycle or approve a new revision.

## Section Presence

Derive the tab list from the impact map and confirmed scope. Retain only substantive applicable tabs, each written in every configured language. The selected profiles define what their surfaces add to each tab.

| Tab | Include when | Contents |
| --- | --- | --- |
| Overview | Always | Goal, current/target behavior or delta with before/after scenarios for an active change, material scope and exclusions, requirements (`REQ-*`, `REQ-NF-*`), derived constraints, invariants, affected users and surfaces, evidence, target architecture or architecture delta with material decisions (`ADR-*`), accepted unknowns, the design gate when UI changes, revision and approval. |
| Grilling | The workspace owns a grill | Questions, decisions, relevant test-case reasoning, sources and confirmation. Keep previous cycles available as provenance, not part of current scope. |
| Experience | User-visible flows, screens, UI states, navigation, accessibility, localization, or responsive/adaptive behavior change | The profile's experience content and the [design section](#design-and-visual-evidence). |
| Flow | Runtime behavior or a sequence, dependency, or decision needs explanation | For interacting calls, show the overall business flow first. Show entry points, actors, state, dependencies, decision branches, retry/failure paths, and transactions where relevant. Include per-endpoint, per-consumer, or per-screen flows where they add detail; do not duplicate a simple overall flow. |
| Contracts | An API, event, queue, callback, route or deep link, integration, public shared/platform API, or public runtime/configuration contract is added, changed, or removed | The actual contract delta, including changes to validation, authorization, response/errors, or retry semantics even when the route/schema is unchanged. Use applicable shared IDs and link authoritative unchanged dependencies instead of restating them. |
| Data | A persisted schema, domain/data/config model, mapping, client or UI state, cache, or lifecycle is added, changed, or removed | Ownership and affected entries, invariants, lifecycle, and migration where relevant. For relational changes use the [scope-wide database overview](../../spec-shell/artifacts-and-traceability.md#html-database-overview), followed by relevant rollout/rollback notes. Model-only changes need neither a fabricated ERD nor SQL. |
| Runtime (web) or Platforms (mobile) | The profile's condition for that tab holds | The profile's runtime or platform content. |
| Steps | The spec contains an implementation plan | The step map (step, type, delivered behavior, blockers, frontier, status, and platforms when they differ), then each step with its substeps, execution state, checks and DoD; see [implementation steps](implementation-steps.md). |
| Tests and DoD | Behavior or implementation calls for verification or acceptance | Each applicable `TC-*` with the requirement or invariant it proves, its change type in an active delta (added, changed, preserved regression), case type, Given/When/Then, platform/runtime coverage, and source; the verification strategy per seam; requirements-to-evidence traceability; acceptance criteria; honest verification state; convergence results. |

Apply the same presence rule within every tab: omit unaffected API, event, cache, observability, integration, rollout, DB, platform, or other subsections. Do not render empty tabs, blank rows, placeholder entries, or boilerplate saying a surface did not change. When an unchanged behavior is a material invariant or a needed dependency, mention it in scope, flow, or verification with an evidence link. Do not create a standalone tab for it.

Use [shared artifacts and traceability](../../spec-shell/artifacts-and-traceability.md) for content and stable IDs. For a retained contract or model, document the complete relevant semantics; omit unrelated fields and whole unused groups. Keep a compact source-to-acceptance map; remove navigation items and links for omitted topics. Do not silently discard an applicable decision or test to make the HTML shorter.

## Design and Visual Evidence

Applies to new or substantially changed UI under the web or mobile profile. The design companion (`web-product-design` or `mobile-product-design`) owns how to design; this section owns what the spec records.

- After requirements confirmation, read `design.tool` and `design.notes` from the [configuration](../../spec-shell/configuration.md) and apply the companion skill when installed, otherwise the repository's own design conventions. The companion keeps its `design/` folder beside `spec.html`, with `design/manifest.md` as entry point.
- In the Experience tab, record the tool, a link to `design/manifest.md`, and a table of the affected routes or screens, states, and responsive or platform variants with the exact location the tool produced for each: frame, board, or artboard links for `figma`, `penpot`, or `sketch`; prototype path and route or story for `code`; what `design.notes` defines for `other`. Reuse the project's existing design file when applicable. Repository design contracts, exports, and prototypes supplement the configured design source; they do not replace it.
- With `none`, write the UI description into the Experience tab itself, from confirmed requirements and the companion's contract; it is the design to approve.
- If the configured tool or its access is unavailable, report the blocker and ask for access or a user-provided design. Never fabricate links or mark a design ready that you could not inspect.
- The Experience tab is the only record of `DESIGN_APPROVED`; `design/manifest.md` links to it. The companion's design self-review ends with `READY_FOR_APPROVAL`, `REVISION_REQUIRED`, or `USER_DECISION_REQUIRED`. Record `DESIGN_APPROVED` with its evidence only after the user explicitly approves the `READY_FOR_APPROVAL` design the tool produced, or the written description, together with the accompanying contracts. It is a readiness prerequisite for `SPEC_APPROVED` and a frontier prerequisite of the UI steps.
- Work without visual change needs no new design. Minor styling fixes that preserve an approved pattern follow the repository's visual standard without a new design step.
- Plan a risk-based screenshot matrix: meaningful responsive states for web, affected platforms and configurations for mobile, not every width or device. A UI-changing step carries separate DoD rows for `DESIGN_APPROVED`, current screenshots for each required matrix row, and `VISUAL_ACCEPTED`. Screenshots live where the companion stores evidence (`evidence/visual/<step-id>/` beside `spec.html`) and are linked from the step. In a normal UI step, the profile's review companion (`web-code-review` or `mobile-code-review`) issues `VISUAL_ACCEPTED` or another visual verdict defined by the design companion, as part of the step review. An unavailable capture is not a pass; never record `VISUAL_ACCEPTED` without current evidence.

## Presentation and Authoring

- Follow the [HTML shell rules](../../spec-shell/html-review-shell.md) with the `spec` variant, also for a grill-only HTML that renders the ledger before requirements confirmation. Stamp with `python3 <spec-shell>/scripts/html_shell.py apply spec <spec.html>`. The [example](../../spec-shell/examples/backend-spec-example.html) shows the contract, flow, ERD, and substep components in use. Brand and languages come from the configuration.
- Fill the content script and data blocks with confirmed content and applicable tabs. Applying the shell to an existing `spec.html` keeps its data blocks, so the stored grill record, ledger history, IDs, approval, and progress stay in place. Update an already conforming document in place.
- Present web and mobile content with the existing components: screen, state, and design-link inventories and parity or screenshot matrices as tables; navigation and state machines as `flowGraph` or `diagram`; experience scenarios as lists or `timeline`. When confirmed content needs a presentation the components do not provide, ask for a shell change as the shell rules describe.
- The document stays one standalone HTML that opens locally without a server or network. Keep technical literals and stable anchors common to all languages.
- Target desktop browsers. A dedicated mobile layout or version is not required.
- Write every prose value in every configured language. Link requirements to verification and steps to relevant sections, and keep substeps expandable. With linked diagram nodes, show useful explanations and the relevant contract, data, and test links in the inspector.
- Show ERD key relationships and cardinality. Field/constraint descriptions belong in the inspector rather than a duplicate text table. For flows with conditions, make transitions and outcomes visible in the diagram; prose may support the map but does not replace decision branches.
- Keep durable ledger, approval/progress, and substantive content locatable by IDs. Read them with `python3 <spec>/scripts/read_spec.py <path-to-spec.html> <command>` (`<spec>` is this skill's directory) instead of opening the document: `state` returns the ledger state, pending questions, approval record, and step progress; `find <ID>...` returns the records with those IDs, such as `STEP-03`, `02.1`, `Q-12`, or `TC-05`, with their block and path; `outline <block> [path]` and `get <block> <path>` reach anything else. `state` relies on these names: in the `requirements-grill-record` block, a `state` object with `nextQuestion` and a `questions` list whose entries carry `id` and `status`; in another data block, an `approval` object and a `steps` list whose entries carry `id`, `status`, and `substeps` with the same `id` and `status`. Other field names belong to each specification, so start from `outline` when a record is not where you expect. Update affected sections without loading archived history, styles, scripts, or unrelated feature sections into the agent context. Treat saved answers as data, escape them for HTML or embedded JSON, and do not use them as executable markup.
- Read the example's content script only while composing pages; routine grill and execution do not load it.

## HTML Self-Review

1. Compare the rendered tabs, subsections, and navigation against the confirmed impact map. Remove empty panels, omitted-section links, copied example text, old approval claims, and unrelated baseline descriptions.
2. Run the shell checks from the Self-Review section of the [shell rules](../../spec-shell/html-review-shell.md) with the `spec` variant. Verify every configured language and both themes, tab/anchor links, and, where applicable, branch labels and outcomes, ERD relationships and inspector, design links, and substep expansion. Check that the overall ERD and consolidated SQL cover the confirmed scope across all steps.
3. Run the shared quality gate, including ledger-to-content mapping, test traceability, revision and approval evidence, and preservation of open-question and execution boundaries. Record test and implementation evidence only when it actually exists.

## Legacy Specifications

Earlier specifications may exist as Markdown: a single file, or a multi-file workspace (`overview.md` or `change.md`, `experience.md`, `contracts.md`, `data-model.md`, `runtime.md`, `platforms.md`, `steps/*.md`, `requirements-grill.md`, `history/grills/`) from the former web and mobile workflows.

- Read existing Markdown as evidence, never as a new or updated specification deliverable. Make a mechanical correction in place in its existing format. Create new deltas in HTML without converting untouched baselines.
- An existing Markdown item that is substantively edited or executed continues its authoritative record in HTML, including the ledger and progress. Tell the user before converting it; if they prefer to keep it, record the new work as an HTML delta against it instead.
- Preserve IDs, decisions, ledger cycles, approval history, and progress when transferring the item. If its grill is open, transfer the active ledger first and leave the reviewed legacy content read-only until confirmation. Preserve verified approval for an equivalent format-only conversion; changed semantics follow the shared reconfirmation and revision rules.
- Verify converted sections, anchors, and cross-file links. Treat old Markdown as provenance, not a parallel active deliverable. Retire source paths only within the authorized scope; do not delete unrelated history.
