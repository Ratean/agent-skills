# Durable Requirements Grill Ledger

Use this ledger whenever the calling skill requires the shared requirements gate. It preserves the interview across context compaction and gives the final quality gate a complete source-to-artifact migration record.

Do not create it for an explicitly quick ticket or for a narrow mechanical case where the calling skill explicitly permits skipping the grill.

# Location and Ownership

The calling skill defines the workspace path and may override ledger storage or archive location, including in-place archival. Apply this protocol to that record, retaining the same states, evidence, and gates. Otherwise use the default file layout below.

In the default layout, create `requirements-grill.md` after the minimum routing facts are known and before the first detailed decision question.

- A new feature owns one ledger in its root workspace.
- An active feature change owns a separate ledger in its active-change workspace.
- A standalone full ticket owns one ledger in its ticket workspace.
- An Epic owns a global ledger, and every child task owns a separate ledger for its independent grill.
- Never share one ledger between independently approved items or create a second active ledger for the same item.

Creating or updating the active ledger is the only workspace content mutation allowed while the requirements gate is open. A document with an embedded ledger may be created in ledger-only form; on reopening, edit only the ledger and its presentation, never the approved specification sections. Ledger evidence and status never grant implementation or publication permission.

# Turn-by-Turn Protocol

Before the first detailed question:

1. Resolve enough routing information to choose the repository, feature or ticket type, owner, and stable workspace slug. Ask a routing question first only when the location cannot be derived safely.
2. Search the calling skill's ledger location for the same item. Resume its active record instead of creating a duplicate.
3. Record the verified baseline, selected domain profiles, initial impact summary, and known constraints.

Before presenting each material question, including shared-understanding confirmation:

1. Use the existing unanswered `Q-*` entry for that decision, or allocate a new one. Save the exact question, ordered options when offered, recommendation, and relevant tradeoff. Do not record only a topic or an intended next question.
2. Set the question to `AWAITING_ANSWER`, leave its answer empty, and point the ledger's next-question field to it. Save successfully before sending the question and waiting.
3. For shared-understanding confirmation, also save the exact consolidated summary being confirmed in that question entry. Refer to register IDs without copying entire registers. Preserve this snapshot if the understanding later changes.

After a substantive user reply that resolves or changes a decision, before asking another question or doing substantial downstream reasoning:

1. Attach the answer to the corresponding pending `Q-*` entry. Do not overwrite a previously answered question; record a changed decision in a new entry linked to the old one.
2. Preserve the user's answer faithfully, including exact business values, names, exclusions, and qualifiers.
3. Write a separate normalized decision so interpretation is explicit. Record only what the user actually stated or what verified code proves. Do not add guarantees the answer did not contain, such as runtime refresh, hot reload, zero downtime, retries, or extra validation; ask instead.
4. Update dependent candidate requirements, decisions, contracts/models, and test cases.
5. Mark contradicted entries `SUPERSEDED` or `CONFLICT`; never silently rewrite or delete history.
6. Clear the answered question's pending marker, refresh current understanding and open questions, and select the next unresolved question or `None`.

Save the answer, dependent changes, question status, current understanding, open-question list, and pending pointer as one coherent ledger update. Check that they agree before proceeding; superseded choices remain in question history, not in the current summary.

For an explanation-only reply, save the user's request and the explanation as a compact clarification under the same `Q-*` before presenting it. Preserve the original question and options, keep its decision answer empty and status `AWAITING_ANSWER`, and leave the pending pointer on it. A clarification does not require a new question ID or establish a normalized decision. If a later short reply could merely acknowledge the explanation, confirm the actual decision rather than interpreting it as consent.

Also update the ledger when repository evidence materially changes the baseline or invalidates a prior premise.

# Recovery After Context Compaction

At the start of a resumed or compacted full-spec turn, locate the active ledger before relying on the chat summary or asking another grill question. Recover context selectively:

1. Read state, current understanding, and open questions/conflicts (sections 1, 2, and 8).
2. Read the exact pending `Q-*`, its ordered options, and any clarifications. Interpret a short answer such as "yes" or "option two" only against that saved question. If no decision answer is available, resume it rather than inventing an answer or moving to a later branch.
3. Load the linked requirements, decisions, facts, contract/model candidates, and cases needed for the current branch. Expand into older questions only to recover a dependency, provenance, or conflict; do not routinely reread all interview history.

If the latest answer is absent from the ledger but still available in the current conversation, record it before proceeding. If its exact meaning cannot be recovered, do not reconstruct it from inference; ask one concrete confirmation question and record the answer.

Repository facts may drift while a grill is long-running. Reverify only evidence that is both material and plausibly stale; record the refreshed evidence without reopening user decisions whose premise remains valid.

Selective turn recovery does not replace the complete current-state and migration checks required before confirmation and final readiness below.

# Identifier and Status Rules

- Use stable `Q-*` IDs for decision questions. Never reuse or renumber an issued ID; gaps are valid.
- Candidate requirements, invariants, decisions, contracts/models, test cases, and acceptance criteria use their final shared ID families from the start.
- Candidate status is one of `CANDIDATE`, `CONFIRMED`, `DERIVED`, `REJECTED`, `SUPERSEDED`, or `CONFLICT`. A material question may use `ACCEPTED_OPEN` only when the calling feature-spec skill permits that unknown and the user explicitly accepts it; full tickets never permit this status at readiness.
- A user answer is not normalized into a stronger, broader, or more specific requirement than the answer supports (see step 3 of the turn-by-turn protocol).
- Every `CONFIRMED` or `DERIVED` item records its source `Q-*` or repository evidence.
- A `REJECTED` or `SUPERSEDED` ID is never reassigned to another meaning.
- Project only current `CONFIRMED` and `DERIVED` entries into consolidated requirements, decisions, and test cases. Keep explicitly permitted `ACCEPTED_OPEN` questions separate. `REJECTED` and `SUPERSEDED` entries remain historical evidence, not active requirements; `CANDIDATE` and `CONFLICT` entries remain unresolved.
- Keep the raw chat transcript out of the ledger. Record each material question, its faithful answer, and the resulting decision once.

# Required Shape

The Markdown example below defines the logical sections and fields. An embedded record preserves their meanings in the calling skill's representation. Write recorded content in the first configured document language (see [configuration.md](configuration.md)) and keep user answers verbatim in the language they were given.

```md
# Requirements Grill: <Title>

## 1. State
- Status: <IN_PROGRESS / AWAITING_CONFIRMATION / CONFIRMED / MIGRATED>
- Kind: <New feature / Active change / Full task / Epic / Epic child>
- Workspace: <path>
- Owner repository: <path / same repository>
- Target repositories: <paths>
- Profiles: <backend / web / mobile>
- Last updated: <ISO-8601>
- Next question: <Q-XX / None>
- Understanding confirmation: <Q-XX with summary snapshot and answer / Not yet>
- Affected earlier approval: <Artifact revision + reason for revision / None>

## 2. Current Understanding
- Problem and goal:
- Confirmed scope:
- Explicit exclusions:
- Preserved behavior:
- Target observable behavior:
- Key technical decisions:
- Main test risks:

## 3. Verified Baseline
| ID | Fact | Evidence | Freshness |
| --- | --- | --- | --- |
| FACT-01 | <Verified fact> | <Code/config/test/item path> | <When verified or against which revision> |

## 4. Questions and Decisions
### Q-01. <Question>
- Exact question text as sent:
- Options in order: <If offered / None>
- Recommendation and tradeoff:
- Why the question is material:
- Depends on:
- Summary snapshot: <Only for the understanding-confirmation question>
- User answer: <Empty until answered; then the exact wording>
- Normalized decision:
- Status: <OPEN / AWAITING_ANSWER / CONFIRMED / ACCEPTED_OPEN / REJECTED / SUPERSEDED / CONFLICT>
- Superseded by: <Q-XX / None>
- Migrated to final artifacts: <REQ-*, INV-*, ADR-*, API-*, EVT-*, INT-*, CFG-*, DM-*, DB-*, STATE-*, TC-*, AC-* / Pending>

## 5. Requirements and Decisions Register
| ID | Statement | Status | Source | Dependencies / note |
| --- | --- | --- | --- | --- |
| REQ-01 | <Requirement> | <CANDIDATE / CONFIRMED / DERIVED / REJECTED / SUPERSEDED / CONFLICT> | <Q-01 / FACT-01> | <Links> |

## 6. Contract and Model Candidates
| ID | Delta or rule | Status | Source |
| --- | --- | --- | --- |
| API-01 | <Contract> | <CANDIDATE / CONFIRMED / DERIVED / REJECTED / SUPERSEDED / CONFLICT> | <Q-01 / FACT-01> |

## 7. Test-Case Candidates
| ID | Requirement / invariant | Given | When | Then | Coverage | Automatable | Status | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-01 | REQ-01 | <Condition> | <Action> | <Observable result> | <Runtime/platform/configuration> | <Yes / No + reason> | <CANDIDATE / CONFIRMED / DERIVED / REJECTED / SUPERSEDED / CONFLICT> | <Q-01 / FACT-01> |

## 8. Open Questions and Conflicts
| ID | Blocked decision | Why evidence cannot settle it | Status | Next step |
| --- | --- | --- | --- | --- |
| Q-02 | <Decision> | <Reason> | <OPEN / ACCEPTED_OPEN> | <Ask next / depends on Q-XX / explicitly accepted as non-blocking> |

## 9. Migration to Final Artifacts
| Source ID | Final IDs | File / section | Migration status |
| --- | --- | --- | --- |
| Q-01 | REQ-01, TC-01 | <Artifact file or anchor / section> | <Pending / Migrated / Not applicable + reason> |
```

Add domain-specific detail where needed, but preserve these sections and meanings.

# Closing, Migration, and Archive

Before asking for shared-understanding confirmation:

- set status to `AWAITING_CONFIRMATION`;
- ensure the current understanding reflects all current `CONFIRMED` and `DERIVED` decisions, with permitted `ACCEPTED_OPEN` questions listed separately; exclude `REJECTED` and `SUPERSEDED` decisions;
- ensure no unexplained `CONFLICT` remains;
- save the confirmation question and its summary snapshot using the write-before-asking protocol, then present that same summary rather than reconstructing it from chat.

After confirmation, record the user's answer against that snapshot, clear the pending marker, set status to `CONFIRMED`, and create or update final specification artifacts. Requirements confirmation does not approve the later final artifacts. The ledger remains active while artifacts are being consolidated and reviewed.

Before the calling skill records final readiness:

- every `CONFIRMED` `Q-*` and every `CONFIRMED` or `DERIVED` candidate ID maps to a final artifact or an explicit `Not applicable` reason;
- every permitted `ACCEPTED_OPEN` question maps to the final feature artifact with the user's acceptance and the reason it does not make implementation ambiguous;
- every final requirement or decision maps back to a ledger question or verified fact;
- no `CANDIDATE`, `CONFLICT`, `AWAITING_ANSWER`, or disallowed open question remains;
- final artifacts contain consolidated truth, not copied interview dialogue.

When these checks and the shared quality gate pass, keep the ledger `CONFIRMED` until the calling skill's required final specification or exact-content approval is recorded. Then set status to `MIGRATED` and archive it where the calling skill specifies. Without an override, move it to `history/grills/<YYYY-MM-DD>-requirements-grill.md` and add a numeric suffix on collision. Do not routinely load archived grills; use them only for provenance, contradiction analysis, or an explicit user request.

Keep source references resolvable after archive, including the ledger's links to final artifacts. Repair paths or anchors without changing recorded questions, answers, or decisions. When a completed active feature change is archived, preserve the entire workspace at `spec/<feature-slug>/changes/archive/<change-slug>/`, including ledger history, step progress, and approval evidence. Synchronize root artifacts first, repair moved references, and never overwrite an existing archive; resolve a destination collision before moving. Removing the active location means moving it, not deleting its history.

Never include the ledger in Jira/Trello publication content. After archive, implementation agents should use the approved specification or ticket artifacts, not the grill history.

If a new material user-owned decision appears before archive, reopen the same ledger as `IN_PROGRESS`. After archive, leave archived interview content unchanged and create a new active record in the calling skill's ledger location, linked to the relevant archive. Continue ID sequences without reuse, record which approval is invalidated, and reconfirm before changing specification content. An open ledger blocks affected old approval even when the spec still shows the previous revision. Do not reopen unaffected decisions.
