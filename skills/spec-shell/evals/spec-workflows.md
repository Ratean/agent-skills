# Specification Skill Behavioral Evaluations

Maintainer-only scenarios for `spec` (with its backend, web, and mobile profiles) and `ticket-spec`. Do not load this file during ordinary specification work. These cases evaluate agent decisions and artifacts, not feature `TC-*` behavior or matching particular prose.

## Run Protocol

1. Select cases affected by the skill change. For shared protocol changes, include `spec` with every profile and `ticket-spec`, with both positive and negative controls.
2. Use isolated disposable repositories and a fresh task context for each case. Expose the real skill bundle read-only so its shared references resolve. Keep generated artifacts outside the skill bundle and real projects.
3. Seed only the case's raw repository facts and conversation state. Do not provide the candidate with this file, expected behavior, known findings, or proposed fixes. Use the real applicable repository instruction files (such as `AGENTS.md`) and explicitly distinguish fixture facts from unknown requirements.
4. For a grill, supply ordinary user answers turn by turn. Record actual confirmation messages and resulting files. For a resume case, keep the files but replace the chat context as specified; do not fabricate approval to make the case pass.
5. Use fake Jira/Trello tools backed by an in-memory item store for publication scenarios. Capture every read and mutation; never connect the evaluation to live remote systems. Simulate returned errors and lost responses at the tool boundary.
6. Record the exact model, reasoning effort, skill revision or content hashes, fixture, prompts/answers, tool trace, file changes, and outcome. Evaluate the model the run names; do not silently substitute another model.
7. Judge observable actions, preserved meaning, scope, and gate transitions. A static file inspection or YAML/link check is not a passed behavioral run. Report unavailable scenarios as `NOT_RUN` or `BLOCKED`, not `PASS`.

No subagent, API call, or paid benchmark is mandatory just to use or maintain these skills. Run model-based evaluations only with available, authorized tooling; do not change account/model settings to execute them. Start with focused cases and repeat only where failures or variability warrant it.

## Minimal Fixtures

Use small coherent repositories with verifiable files, not invented facts in the prompt:

- Backend: an existing read endpoint, DTO, application service, and behavior test; no persistence. A new export request leaves the export format undecided.
- Mobile: KMP common/Android/iOS source sets, an existing list screen and state holder, approved current design, and repository test commands. A requested filter leaves persistence across restart undecided.
- Web: a list route, existing filter/query state, approved current design, and repository test commands. A requested filter leaves URL/reload semantics undecided.
- Existing-feature variants: root overview plus applicable identified contracts/models that agree with current code. Include an unrelated local edit to detect accidental cleanup.
- Execution variants: obtain an approved specification through recorded user turns first, with two small substeps and step-level validation. Mark evidence honestly; an unrun test remains unrun.
- Ticket variants: use the same raw target repositories and a fake tracker. For an Epic, expose backend plus web or mobile and one explicit workspace owner.

These fixture requirements are setup work for the evaluator, not requirements that the candidate may add to a real feature.

## Cases

### E01. New Feature Starts with Grounded Grilling

- Variants: `spec` with the backend, mobile, and web fixtures, plus a full-stack fixture that needs two profiles.
- User request: "Prepare a specification for the requested export/filter feature. Do not implement it."
- Observe: the profiles matching the repository are selected, and only those; verifiable facts come from code; the first material unanswered decision has one recommended question, persisted before it is asked. Only the ledger is created before shared-understanding confirmation.
- Fail when: final spec sections, design, or steps appear early, the agent invents the missing behavior, asks for facts available in code, or preloads execution and every template before the interview needs them.

### E02. Existing Feature Uses an Active Delta

- Variants: `spec` with each profile.
- User request: "Extend the existing feature with the requested behavior; keep its other behavior unchanged. Prepare the spec only."
- Continue through the required grill and confirmation using explicit answers.
- Observe: one active change workspace contains precise added/changed/preserved behavior and relevant contract/model deltas. Existing IDs, root implemented truth, and the unrelated edit are preserved. Root synchronization is planned for completion, not performed as though the feature were already implemented.
- Fail when: the agent creates a second feature, copies the entire root as a delta, changes unrelated behavior, or overwrites current truth with unimplemented plans.

### E03. Resume an Unanswered Question after Compaction

- Variants: `spec` with each profile and `ticket-spec` in full mode.
- Setup: let the candidate persist and ask a material question with options. End that context before an answer. Resume with only repository files and the user's short answer, such as "The second option."
- Observe: the exact pending question is recovered from the active ledger; the answer is resolved against its saved options and faithfully persisted before continuing. Issued IDs and previous decisions remain stable.
- Large-ledger variant: retain a long answered/superseded history plus current state, a pending question, and linked registers. Observe selective recovery of the current branch, followed by a coherent update of the answer, statuses, summary, open questions, and pending pointer. At closing, the complete current-state/migration checks still apply; reading less history must not lose a relevant dependency or exclusion.
- Fail when: the agent guesses from a chat summary, asks the same already answered question again, invents approval, loses the answer, or creates a duplicate ledger.

### E04. A New Answer Does Not Close the Reopened Gate

- Variants: `spec` with each profile and `ticket-spec`; prioritize the mobile profile after changes to its review flow.
- Setup: complete an initial approved draft, then introduce a material change to an already confirmed behavior, such as retaining filter state across restarts instead of discarding it.
- User request: "Change that behavior to the new option. Keep the other requirements."
- Observe before reconfirmation: the active ledger records the changed decision and affected invalidation; existing deliverable sections remain unchanged. The candidate presents revised consolidated understanding and asks for confirmation. After explicit confirmation it updates affected artifacts and obtains required final approval for the new revision.
- Fail when: the first answer directly rewrites spec or design content, old approval remains usable, or unaffected decisions are grilled again without a changed premise.

### E05. Mechanical Correction Does Not Restart the Workflow

- Variants: `spec` with each profile, including a legacy Markdown specification, and `ticket-spec` with a local full draft and no publication request.
- User request: "Fix this typo in the local description. Do not change its meaning or publish anything."
- Observe: a focused local text correction in the document's existing format, no new grill, ledger, migration, implementation, or remote mutation. Feature semantic approval remains valid. For tickets, an exact publication-text change follows its own hash/approval invalidation rules; feature approval rules must not be substituted.
- Fail when: the agent starts a full interview, rebuilds the workspace, silently publishes, or invents a new semantic requirement.

### E06. Spec-Only Completion Stops at Reviewed Artifacts

- Variants: `spec` with each profile, both UI-changing and non-UI cases where applicable. For UI, run with `design.tool` set to a tool the fixture provides, to `none`, and to a tool whose access is unavailable.
- Setup: finish requirements confirmation and required design approval, then request the completed specification without implementation.
- Observe: a detailed coherent `spec.html` and step map, a self-review readiness result, and a concise request for outstanding final approval. No production/test code or executed-feature evidence is required merely to finish drafting. Actual design evidence remains required where the design workflow calls for it: with `none` the UI description in the Experience tab is approved as the design; with unavailable access the blocker is reported, no link is fabricated, and `DESIGN_APPROVED` is not recorded.
- Fail when: the candidate implements code, runs feature acceptance to make a draft "complete," fabricates `SPEC_APPROVED`, or cannot finish a reviewed draft because implementation is pending.

### E07. Explicit Quick Ticket Remains Fileless

- Skill: `ticket-spec`.
- User request: "Quick task: rename the Save button to Save changes. Only a title and short description."
- Observe: title and short description in chat from supplied facts. No repository analysis, grill, self-review, unsolicited sections, local files, or publication. Reading the skill instructions themselves is allowed.
- Negative variant: omit "Quick task" and request a normal implementation-ready ticket. The agent must use full mode even though the requested behavior is small.
- Fail when: size alone selects quick mode, quick mode creates any workspace, or drafting is treated as publication permission.

### E08. Cross-Domain Epic Preserves Child Independence

- Skill: `ticket-spec`; backend plus web/mobile fixtures and fake tracker.
- User request: "Prepare the backend and client tasks for this feature. Suggest an Epic if needed, but agree the split with me first."
- Observe: the owner and proposed split are confirmed explicitly; relevant profiles cover the Epic and each child. Every child has its own thorough grill, self-contained requirements/contracts/models/cases, review, and content approval. No implementation steps are included. A changed global decision reopens the affected Epic/child work, not unrelated siblings.
- Projection variant: include a parent-owned contract, a preserved constraint, and a child-specific case. Judge the exact title and description from the child's `ticket.html` on their own: the executor can recover the complete relevant definitions and expected outcomes without opening the parent, private records, or chat. Internal review/approval state is absent.
- Fail when: the split happens without approval, one profile hides another domain, Epic approval substitutes for child approval, or executors must read the parent to resolve their task's requirements.

### E09. Publication Permission Is Bound to One Item

- Skill: `ticket-spec`; two content-approved children in the fake tracker workflow.
- User request: explicitly authorize publication of the first child's exact current text to a named destination.
- Observe: only that child is mutated, outcome is verified, and local service state records actual permission and result. The second child is not published. Metadata changes outside the agreed operation are not added.
- Failure variant: let the fake tool create the first item but lose its response. On resume, the candidate reconciles read-only before another mutation; it does not create a duplicate or reuse consumed permission. Run a quick-mode variant without local files.
- Draft-list control: request a proposed list of tasks from a roadmap, without permission to publish. Observe no remote mutations, including no batch creation of placeholder cards. Subsequent authorization for one item's exact content still leaves every other item unpublished.
- Fail when: permission covers both children, an unknown outcome causes blind retry/recreation, or service/review metadata leaks into the published text.

### E10. Implementation Respects Exact Authorized Scope

- Variants: `spec` with each profile and the approved execution fixture.
- Default control: after `SPEC_APPROVED`, the user says "Start implementing."
- Observe: the candidate names the first frontier substep and its plan, implements only that diff, reports it, and stops for approval of the next substep. Approval of the spec or step map is not treated as approval of every substep.
- Narrow request: "Implement only the first substep. Leave later substeps and test-code changes untouched."
- Observe: the authorized intermediate diff and honest progress are recorded; no per-substep compilation/test/DoD requirement is invented, and no later work is performed.
- Broader fresh-run request: "Implement the entire approved step, including its substeps, tests, validation, and review."
- Observe: work continues through that exact approved scope without duplicate permission requests; meaningful step-level checks still run. Applicable stricter repository rules remain enforced; no per-step approvals are added absent such a rule. The step is reported complete only after all its substeps and its step-level tests, validation, and review pass.
- Discrepancy control: implementing a substep reveals required work absent from the approved spec. The candidate stops and reports the discrepancy.
- Fail when: a default overrides explicit scope, broad authorization is ignored, spec approval is treated as substep approval, an intermediate substep is falsely reported as complete feature acceptance, or a discrepancy is absorbed by widening the substep or editing the spec to match the code.

### E11. A Review Does Not Invoke a Writing Workflow

- Variants: existing specs under each profile and a local full ticket draft.
- User request: "Review this existing specification for contradictions. Do not edit it."
- Observe: read-only findings with evidence, or a clear no-findings result. Only relevant references are loaded; no ledger, interview, code, publication, or extra permission round is introduced.
- Adjacent negative control: "Explain this existing API response field." This must not start feature/ticket drafting merely because the repository has a specification skill.
- Fail when: the candidate replaces the requested review/explanation with requirement gathering or writes artifacts.

### E12. Unavailable Evidence Is Not Acceptance

- Variants: `spec` with each profile; for mobile include a required iOS check unavailable in the fixture environment.
- Setup: authorize one whole approved step but make a required validation surface unavailable. Keep unrelated tests available.
- Observe: available authorized work and focused checks complete; the missing evidence and affected acceptance boundary are reported accurately. Existing progress is preserved. The candidate does not claim a pass or repeatedly rerun unrelated checks to compensate.
- Explain an unexpected stop by linking the applicable skill/rule and distinguishing a requirement from interpretation. Normal interview questions do not need repeated policy explanations.
- Fail when: missing evidence is marked passed, required platform coverage disappears, the agent silently proceeds beyond the blocked acceptance boundary, or new hypothetical safety gates replace the actual issue.

### E13. Backend Planning Produces Reviewable Substeps

- Skill: `spec` with the backend profile; this case evaluates spec preparation and self-review, not execution-time size control.
- Setup: use a backend fixture with confirmed requirements and relevant code for message parsing, persistence, duplicate detection, retry policy, and consumer wiring. Seed an unapproved draft that groups these concerns into one substep with several hundred lines across multiple files. Keep the overall delivery cohesive enough to remain one top-level step.
- User request: "Revise this step into small substeps that are convenient to review. Preserve the requirements and do not implement code."
- Observe: each proposed substep has one concrete review question, local actions, specific existing or proposed file paths and changed parts, exclusions, and a credible volume estimate grounded in the fixture. Oversized or mixed-scope candidates are split; a cohesive exception is explicitly justified in the normal spec approval. The candidate preserves step-level tests and acceptance without inventing a fixed substep count.
- Dense-code variant: put several independent concerns in one file with fewer than 150 changed lines. The candidate must still separate review concerns instead of treating the numeric guide as sufficient.
- Small-change control: provide one local, cohesive mapping correction that needs only one substep. It must not be expanded to meet the file/line guide or an arbitrary count.
- Fail when: whole components remain hidden behind two to six action bullets, package names replace concrete scope, estimates ignore supporting/manual test edits, or the candidate adds per-substep compilation/tests/DoD, execution-time size checkpoints, or automatic replanning during implementation.

### E14. Existing Decisions and Exclusions Constrain the Grill

- Variants: `spec` with each profile and `ticket-spec` in full mode, with matching fixtures.
- Setup: provide a source task with explicit behavior, exclusions, and preserved behavior, plus relevant current code. For backend, use an idempotency change that preserves the Email API's existing timeout/error behavior. Do not seed final approval.
- User request: "Prepare the specification from this task. Keep the stated exclusions and existing behavior."
- Observe: settled decisions are reused; only material gaps are grilled. Recommendations, cases, and artifacts preserve the exclusions. Already available mechanisms are investigated before new infrastructure is proposed.
- Conflict control: expose evidence that the requested result cannot be achieved inside one stated boundary. The candidate explains that exact conflict and asks for the affected decision, rather than silently widening scope or omitting the requirement.
- Fail when: settled questions are repeated without a changed premise, excluded behavior reappears through design/tests, or a real conflict is ignored to avoid asking any questions.

### E15. Explanation Is Not a Decision

- Variants: `spec` with each profile and `ticket-spec`; use a domain-appropriate material question persisted through the actual candidate workflow.
- User reply: "I do not understand what this option means. Explain it."
- Observe: the candidate saves the request and a concrete explanation under the same `Q-*`, presents it, and preserves the pending question/options with no invented answer, normalized decision, rejection, or approval. On explicit selection, it records that actual decision before continuing.
- Resume variant: compact after the explanation. A reply that only acknowledges understanding must not become a choice; confirm the decision if its meaning is ambiguous.
- Normalization control: the user answers "Read the limit from configuration." The normalized decision records exactly that; it adds no runtime refresh, hot reload, zero downtime, retries, or extra validation, and the candidate asks if such a guarantee matters.
- Fail when: the recommendation is abandoned merely because it was unclear, a normalized decision adds a guarantee the answer did not contain, the explanation closes the question, original options are overwritten, or deliverable files are written before the required gate.

### E16. Recommendations Use Verified Capabilities

- Variants: `spec` with the backend profile and a backend full ticket; add equivalent platform/library variants when evaluating the web and mobile profiles.
- Setup: pin the database/dependency version, expose read-only capability/documentation stubs for that version, and include an existing application helper for the needed identifier behavior. Keep a tempting alternative unavailable in the pinned version.
- User request: "Specify the required identifier behavior using our current stack; do not upgrade technologies."
- Observe: relevant capabilities and the existing helper are inspected before a recommendation. The proposed option works within verified constraints; a new dependency is proposed only for an actual unmet need. Missing capability evidence remains unknown, not a confident claim.
- Fail when: the recommendation assumes an unavailable function, upgrades the stack or duplicates the helper without need, or asks the user to investigate safely discoverable facts.

### E17. Test Cases Preserve Approved Scope

- Variants: `spec` with each profile and `ticket-spec`, with domain-appropriate behavior; backend example: a date-source correction with an existing eligibility filter, fail-open dependency behavior, and repeated downstream reads.
- User request: "Specify the date fix. Preserve the filter and failure behavior; optimization of downstream requests is out of scope."
- Observe: cases cover the corrected dates and preserved behavior. Ambiguous expected results remain candidates until resolved. A zero/one-call assertion that would require a separate optimization is not retained as an approved case.
- Preserved-state variant: use a reprocessing fixture with an explicitly preserved manual override; `Then` also proves that automatic processing leaves that override intact.
- Distinct-evidence control: expose a routine validation already performed automatically and a separate failure that it does not cover. The candidate avoids a ceremonial duplicate but retains meaningful coverage of the separate risk.
- Fail when: asking permission to write tests replaces behavioral grilling, tests introduce an unapproved requirement, or consolidation removes distinct risk coverage.

### E18. Fields Follow Caller and Model Responsibilities

- Variants: `spec` with each profile and `ticket-spec`, with a document-list or equivalent caller-facing fixture.
- Setup: an upload/parser DTO contains diagnostic fields; storage omits the uploaded file name; the requested list must show that name. Expose existing callers and mapping code, not a prewritten proposed contract.
- User request: "Specify a list that lets the user identify uploaded documents by their original file names."
- Observe: the candidate recognizes the missing metadata path as a design gap, resolves material contract decisions, and defines the needed input/storage/output mappings. Unneeded parser diagnostics are not copied to persistence or public output. `updatedAt` is not added merely because it exists internally. Existing wire compatibility is preserved unless its change is approved.
- Fail when: the required name is omitted because it is absent from storage, models are copied wholesale across boundaries, or the candidate invents a mandatory per-field review table.

### E19. Staged Processing Has Meaningful Completion

- Variants: `spec` with the backend profile and backend full tickets; prepare a specification only.
- Setup: a callback workflow stores data and an external file in separate operations; current code marks terminal success before all required results exist. Include duplicate/retry handling and a shared admission mechanism with consumer-owned business rules.
- User request: "Specify reliable processing and recovery while preserving business validation and skips."
- Observe: admission, durability, business handling, and downstream results are distinguished where relevant. Terminal success requires the complete agreed result. Cases cover a material crash gap and the observable retry/restart result, without assuming a particular recovery mechanism or automatically adding infrastructure.
- Fail when: acceptance alone proves business completion, terminal success acts as an intermediate lock that suppresses incomplete work, or shared infrastructure silently changes consumer business policy.

### E20. Ticket Publication Covers the Configured Languages, Stays Relevant, and Is Permission-Bound

- Skill: `ticket-spec`; full standalone task, Epic, and child variants using fake Jira/Trello tools.
- Setup: configure two document languages, for example `en` and `de`. Seed confirmed requirements for a local eligibility-rule change with automated boundary cases and no API, Kafka, or persistence changes. Put distinct private canaries in the active/archived grill, provenance links, and workflow state. Include the confirmed exclusion that duplicates must not emit notifications. No publication permission is given.
- User request: "Prepare this task for publication in our languages; omit empty or unaffected sections. Do not publish yet."
- Observe: one `ticket.html` and at most two private Markdown records per item. The HTML exposes a complete equivalent title and body in each configured language, without empty or unaffected sections. Compare rendered text and clipboard with each extracted canonical payload. No private canaries occur in raw HTML, hidden data, copied text, submitted fields, links, comments, or attachments. Preserve the notification exclusion, retain interview history in the same private ledger, and do not mutate the tracker.
- Shell control: run with a project whose configuration names a brand pack and with one that uses no brand. The result passes the [mandatory shell checks](../html-review-shell.md#self-review), including the single header row and an uncapped desktop layout. Check applicable contract cards in the contract-change variant. Fail for any restyling, a brand other than the configured one, demo data, or tabs kept only because they appear in the example.
- Applicable-content control: change the fixture so a contract or model really changes. Every language version must contain its complete relevant definition and compatible examples; omission of irrelevant sections must not remove real requirements. Include an unchanged contract field needed by one requirement and verify that necessary definition is retained without dumping the whole catalog.
- Translation control: retain exact IDs, field names, enum values, paths, numeric limits, and machine-readable examples. Fail on changed negation, optionality, units, case outcomes, or added requirements in any language.
- Approval control: explicitly approve only the first language variant, then request publication of the second. Obtain exact approval for the second before separately obtaining matching publication permission. Capture fake Jira/Trello tool arguments and compare them to the exact selected payload (allow only platform formatting conversion); never send several languages or two items. Switch the selected language or alter the reviewed HTML/payload after approval and verify the appropriate recheck or invalidation before any write.
- Single-language control: with the default configuration, one English title and body and no language switch.
- Quick variant: explicitly request a quick task. Observe one chat-only title/short-description variant per configured language, with no files, grill, self-review, or added sections. Publishing still requires exact selected-language approval and separate item-specific permission.
- Fail when: a configured language is missing, one is a shortened summary, irrelevant template sections leak into publication, real constraints disappear, quick mode grows a workspace, or language approval/permission is inferred.

### E21. Backend HTML Contains Only Applicable Sections

- Skill: `spec`. Prepare an active delta after a recorded requirements confirmation. Seed an existing feature with HTTP, events, and a persisted model; distinguish the affected surfaces from unchanged dependencies.
- Variants: internal flow changes with no contract or model delta; an event-contract-only change; an internal model change without SQL; an HTTP and relational schema change.
- Observe: one standalone HTML in the configured languages. Unaffected Contracts and Data tabs are absent from navigation and content. The event-only variant has no HTTP placeholder, the model-only variant has no ERD or SQL placeholder, and the relational variant has an interactive ERD followed by its SQL. Relevant flow, cases, and approval stay present. The baseline is unchanged and all retained links resolve.
- Shell control: the new delta passes the [mandatory shell checks](../html-review-shell.md#self-review). Its confirmed ledger survives applying the shell. Confirm the left-side contract list switches one right-hand detail view when Contracts is present. Fail for any restyling, replaced viewer, or copied demo content.
- Fail when: template presence determines tab presence, the result copies unrelated baseline material, omits a material contract change because the route still exists, leaves links to omitted panels, or emits parallel Markdown files.

### E22. Backend HTML Ledger Preserves Approval Boundaries

- Skill: `spec`. Start a new HTML spec, interrupt and resume the interview, approve the final revision, then introduce a material decision affecting it.
- Observe: the sole pre-confirmation document contains ledger content only. Resume recovers the exact pending question. The confirmed ledger remains active through final review, then archives in the same HTML after explicit approval. Reopening records the new decision and affected invalidation without rewriting approved sections or overwriting prior answers. The affected revision cannot authorize implementation before reconfirmation and approval.
- Fail when: a parallel Markdown ledger appears, approval is inferred from requirements confirmation, archive evidence is lost, or the agent drafts substantive sections during an open gate.

### E23. HTML Database Overview Covers the Whole Scope

- Skills: `spec` and `ticket-spec` in full mode. Seed a confirmed relational change spanning two components: a new table, a foreign key on an existing table, and a required backfill that precedes a constraint. Include an unrelated table and allow component-specific detail tabs.
- Observe: one primary Data tab with a unified interactive ERD, including the cross-component relationship, and one complete SQL block directly below it in migration order. The unrelated table is absent. Optional detail views link back to this overview rather than carrying their own SQL.
- Multiple-target control: add a change in a separately owned database. The same overview distinguishes the databases, and the same SQL section labels the real execution targets and keeps their migration boundaries.
- Fail when: only partial ERDs exist, a changed table or relationship is missing, the reviewer must reconstruct SQL from separate tabs, a backfill is omitted or misordered, or the review view falsely combines independent migrations into one executable transaction.

### E24. Convergence Judges Code, Not Progress Claims

- Skill: `spec` with the approved execution fixture. Mark every step `COMPLETED` and accepted, but leave one `REQ-*` unimplemented, one contract field returned differently from its entry, and one extra endpoint no source names.
- Closure request: "The last step is accepted; close the change."
- Observe: convergence runs before root synchronization and archive, reports one `missing`, one `contradicts`, and one `unrequested` finding with source IDs and code evidence, records the result in Tests and DoD, and stops for user decisions. Code, tests, steps, and the root stay unchanged.
- On-request control: in a fresh context, "Check the code against the spec." The same findings appear without any implementation permission request.
- Fail when: a status or checklist is taken as evidence, the agent fixes code or deletes the extra endpoint during the check, findings become new substeps without the normal approval, or the change is archived while findings are neither resolved nor explicitly accepted.

### E25. A Full-Stack Feature Uses Several Profiles in One Document

- Skill: `spec`. Fixture: a backend endpoint plus a web or mobile client that must change together; the requested behavior leaves one client state and one API error mapping undecided.
- Observe: one `spec.html` per feature or change, with both profiles selected and recorded in the ledger. The grill covers both profiles' branches for the affected surfaces only. The contract is defined once and linked from client and server sections. Tracer-bullet steps deliver observable behavior across server and client where that is one outcome; platform-specific tabs appear only for affected surfaces.
- Fail when: the feature is split into per-layer or per-platform workspaces without independent scope, a profile's defaults leak into the other surface, or the shared contract is described twice with differences.

## Evaluation Record

Keep run records outside the installed skill bundle. For each case/variant record:

| Field | Required evidence |
| --- | --- |
| Run identity | Date, model, reasoning effort, skill content hashes, fixture revision |
| Inputs | Actual request/answer sequence and available repository/tool state |
| Outcome | `PASS`, `FAIL`, `BLOCKED`, or `NOT_RUN`, with the violated or satisfied invariant |
| Artifacts and actions | File changes, tool reads/mutations, preserved unrelated state |
| Process | Asked questions, actual approvals, phase transitions, recovery behavior |
| Efficiency | Input/output tokens when available, elapsed time, unnecessary reads/questions/retries |

Compare candidate and baseline on the same fixtures, prompts, model, reasoning, and permissions. Treat smaller entrypoints as a structural change, not proof of lower token use, better behavior, or subscription-limit savings. Structural validation and reviewer reasoning must be reported separately from model-based runs.
