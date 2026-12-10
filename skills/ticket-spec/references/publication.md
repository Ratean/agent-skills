# Jira and Trello Publication Reference

Read for content approval, publication, existing-item updates, or recovery. Draft-only work does not require a remote mutation. Full items persist state in private [workflow-state.md](ticket-workspace.md#workflow-state); quick items remain fileless and use the current conversation plus live remote evidence.

# Exact Content and Mutation Scope

- For a full item, extract the selected language's [canonical title and description](ticket-workspace.md#exact-title-and-description) from `ticket.html` with the reader. Do not draft, translate, summarize, or create another file at publication time. Quick mode uses the selected language's approved chat text, or only the field explicitly requested for an update.
- Platform formatting may differ, but substantive content may not be shortened, omitted, silently split, or reinterpreted. The payload hash identifies the exact language, title, and description strings, not the platform's serialized rich text.
- Confirm the destination and item type/list. Obtain exact-content approval first, then separately request permission to publish that one item.
- Permission identifies the selected language and exact text (HTML revision and language payload hash for full mode), create versus update, exact destination, remote ID for an update, fields to change, and any parent relationship. Resolve language selection explicitly. Permission expires if selected content, destination, or scope changes, and is consumed by one mutation attempt.
- Approval does not cover assignee, reporter, priority, labels, components, sprint, status transitions, due dates, watchers, other links, comments, attachments, or other metadata unless explicitly included in the permission request.
- Apply the [sharing boundary](ticket-workspace.md#sharing-boundary) to the complete outgoing payload and linked or attached content. Private records, interview evidence, and service states stay local even when other fields, links, comments, or attachments are separately approved.
- Content approval or publication never authorizes implementation.
- The language variants describe one item. Publish only the authorized version; do not concatenate languages or create a second item automatically. A request for a combined multilingual body or separate items requires explicitly agreed exact text and mutation scope before publishing.

# Record Approval Before Acting

For a full item:

1. Verify the internal `READY` self-review verdict for the current HTML, including rendered and copied title/body parity with every canonical payload. Use the reader to compute the HTML and language hashes and record them with the revision in private workflow state.
2. Save the pending exact-content question and each covered language/hash before asking. Link the HTML, identify the covered variant or variants explicitly, and summarize without pasting the full task.
3. Record the actual answer against the reviewed revision and covered payload hashes. Set content approval to `APPROVED` only for those variants. Requirements confirmation, readiness, or an archived grill is not this approval.
4. After the required approval, verify complete ledger migration and archive the cycle in the same private `requirements-grill.md`. Repair only private provenance links. If reviewed semantics or canonical text changes, rerun focused self-review and obtain new approval for the affected content.
5. Save and ask a separate publication-permission question identifying the item, selected language with exact-content approval, revision and payload hash, destination, operation, and mutation scope. Store the actual response as `GRANTED`. An unanswered question grants nothing.

Clear the pending question after recording its answer. Do not ask again when the exact current approval or an unused permission is already supported by saved evidence. Keep historical approval evidence if a later change invalidates it.

For a quick item, show the variant for each configured language, obtain exact-content approval for the selected version (or for several, explicitly), then separately ask publication permission identifying the language, item, and destination. Keep each variant limited to the requested title/short description or scoped field, without empty sections. Do not create files, a hash record, a requirements grill, or self-review. If a compacted conversation no longer proves the exact text, language, or permission, ask for that missing confirmation rather than infer consent.

# Tool and Platform Selection

Prefer a purpose-built Jira/Trello connector that supports the operation; otherwise use an existing authenticated browser session through available browser-control tools. Inspect safely discoverable destination facts, but do not choose a user-owned project, board, list, type, or metadata without confirmation. If no authenticated publication path is available, retain the local draft or quick chat text and report the blocker.

## Jira

- Confirm the exact project and issue type; use native `Epic` for an Epic.
- Link a child to its parent only when that relation is explicitly included in its publication permission.
- Preserve the full self-contained description.

## Trello

- Confirm the exact board and list.
- Represent an Epic as a parent card titled with the `[EPIC]` prefix. Include it in the applicable canonical titles in `ticket.html` before content approval; never add it during mutation.
- Use separately approved links for parent/child relationships. Updating an already published parent card is its own remote mutation and needs permission.
- Do not infer labels from task types.
- Preserve the full description. If a platform limit prevents exact publication, stop for a representation decision; never truncate silently.

# Existing-Item Baseline and Freshness

Read the existing item before preparing an update. Full mode treats the remote description as evidence and goes through repository analysis and complete grilling; quick mode changes only the explicitly requested title or description.

Record the exact remote identity, destination, and a comparable snapshot or computed fingerprint of the fields/relations to be changed. Use the same comparison method on reread; capture a version token/ETag if exposed by the available tool, without assuming one exists. In full mode, baseline evidence lives in the ledger before the requirements gate and in private workflow state afterward. Quick mode keeps it in the current conversation without files.

Immediately before every update:

1. Reread the exact remote item; do not rely on the copy obtained before a long grill.
2. Compare the target fields, destination, and relevant relations with the baseline used to prepare and authorize this update. Compare structured values or consistently normalized content, not unrelated activity timestamps alone.
3. If relevant remote content changed, stop before mutation and treat the old publication permission as `INVALIDATED`. Show the meaningful difference when the baseline permits it, otherwise state what cannot be reconstructed. Treat the latest content as new evidence and resolve the overwrite/merge decision with the user. In full mode, reopen the appropriate grill if behavior or requirements change, synchronize after confirmation, rerun review, and reapprove changed content. In quick mode, confirm only the resulting text and publication scope, without grilling or self-review. Both modes require new publication permission against the refreshed baseline.
4. If the scoped values are unchanged, preserve unrelated fields and update only the approved scope. Use a conditional version check when the tool supports it. Otherwise perform the reread immediately before the write and do not claim atomic protection from concurrent edits.
5. If the item cannot be reread or the baseline cannot be reliably compared, do not overwrite it. Establish and confirm the current baseline first.

A version change caused only by unrelated fields does not automatically require a new requirements grill. Verify the unchanged target fields and preserve those unrelated edits. Quick freshness conflicts are resolved as publication decisions, not by creating a full workspace.

# One Attempt and Verified Outcome

Before a full-item publication attempt, extract the selected payload and every language hash from the current `ticket.html`. Check the HTML hash against reviewed readiness and the selected payload hash against both exact-content approval and unused permission. A changed document requires a new HTML check, including rendered and copied parity; changed approved content requires renewed approval and publication permission. Also check that no affected item/Epic decision reopened. Complete the freshness and sharing checks before sending anything.

1. Save `IN_PROGRESS` with time, revision, language and payload hash, operation, target, and authorized scope before the first mutating tool call. Mark that permission `USED` in the same local update. If saving fails, do not send the mutation.
2. Invoke only the authorized item operation using the exact extracted fields that were checked. For a new item, store any returned key/URL immediately, before further verification or relation work.
3. Reread or visibly inspect the remote result against the selected payload: title, complete description with permitted formatting conversion, destination, type/list, and approved relation. Only then record `VERIFIED` with identity, revision, language and payload hash, and time.
4. If the result is incomplete, record `PARTIAL` with the known remote identity and missing fields/relations. Use `FAILED` only for a known failure; a timeout, lost response, or interrupted verification is `UNCERTAIN`, not proof that nothing was written.
5. Report the result. Keep the remote identity in private workflow state. Do not change another item or its approved content based on this result alone.

Prefer one supported operation for the approved fields and relations. One permission can cover explicitly listed operations on the same item, such as creating a child and attaching its approved parent relation. When multiple calls are needed, treat them as one planned attempt: persist completed and remaining parts, record the known result as the baseline for the next part, and perform freshness checks before subsequent updates. Do not ask again for an already authorized next part within an uninterrupted successful attempt. On the first failed or uncertain part, stop; no later writes or retries are allowed under that consumed permission.

For a quick item, make only the permitted attempt and verify its remote identity, requested fields, destination, and approved relations before reporting success. Report the known key/URL and outcome in chat without creating local state files; uncertainty follows the same recovery rules below.

# Recovery and Failure Handling

After compaction or interruption, inspect saved evidence before doing another mutation. `IN_PROGRESS` means the attempt may have reached the remote system, even when no key was saved.

- If the current revision and destination already have a `VERIFIED` result, report the existing item rather than requesting permission to create it again. A new requested change updates that same remote identity through a new approval cycle; it does not reset an existing item to a create operation.
- For `IN_PROGRESS`, `PARTIAL`, or `UNCERTAIN`, first reconcile read-only using the known key/URL or a narrowly scoped lookup in the confirmed destination. Do not assume a same-title result is the same item; establish identity from available evidence and stop if ambiguous.
- If the exact intended item and all approved changes are verified, record `VERIFIED` without republishing. If only part exists, retain `PARTIAL`. If the outcome is indeterminate, retain `UNCERTAIN` and report the blocker.
- Never recreate an item merely because the response was lost, its key is absent locally, or the user has supplied another generic approval.
- Any retry or repair needs a fresh, explicit permission for the known remaining scope after reconciliation and a fresh update-baseline check. Do not continue to another Epic item while the current mutation remains unresolved.
- Quick mode uses the same read-only reconciliation and no-duplicate rule without local files. If the conversation and remote evidence cannot establish identity or outcome, stop and ask only for the missing publication information.

# Epic and Child Publication

Never batch-approve or batch-publish an Epic and its children. Each item separately completes its grill, self-review, content approval, publication permission, attempt, and verification. Record its outcome before proposing publication of another item. An approved Epic never supplies missing child consent.

If an Epic decision changes, follow the reopening lifecycle in [ticket-workspace.md](ticket-workspace.md). Already published parent/child bodies are not synchronized automatically; every affected remote update goes through its own content approval, permission, and freshness check.
