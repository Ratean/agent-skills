# Workflow Rules and User Intent

Read with the entrypoint of `spec` or `ticket-spec`. This reference interprets shared rules; the calling skill still owns its modes, artifacts, and execution or publication permissions.

## Requirements, Defaults, and Recommendations

- Follow higher-priority instructions and applicable repository rules. Explicit user instructions take precedence over skill guidelines within those boundaries; a skill must not replace the requested deliverable or expand authorized work.
- Required gates express the agreed workflow: requirements confirmation, final specification or exact-content approval, and implementation or item-specific publication permission are distinct. Never invent consent or infer one gate from another.
- Defaults apply only where the user has not specified otherwise. Honor an explicitly authorized narrower or broader execution scope without requesting the same permission again. A generic continuation does not waive an unresolved gate or authorize a different item.
- Recommendations such as preferred step boundaries and verification seams guide judgment. Use a justified alternative when the approved behavior and constraints require it; do not turn a preference into a new approval gate.
- Do not silently waive an agreed requirement. If the user explicitly changes the workflow, apply that instruction within higher-priority boundaries and explain any affected readiness or permission limit; never retain an approval claim for a gate that did not pass.

## Canonical Owners

| Concern | Owner |
| --- | --- |
| Material questions and shared-understanding confirmation | [requirements-and-test-grill.md](requirements-and-test-grill.md) |
| Pending questions, answers, reopening, compaction recovery, and archive | [requirements-grill-ledger.md](requirements-grill-ledger.md) |
| IDs, traceability, feature revisions, and approval evidence | [artifacts-and-traceability.md](artifacts-and-traceability.md) |
| Self-review checks | [quality-gate.md](quality-gate.md) |
| Document languages, brand, and design tool | [configuration.md](configuration.md) |
| Mode, artifact shape, open-question policy, and permitted skips | Calling skill and its workspace reference |
| Platform-specific analysis, grill branches, cases, and artifact content | The selected profiles in the `spec` skill's `profiles/` folder |
| Execution scope and acceptance | The `spec` skill's `references/execution.md` |
| Exact content approval and remote mutations | The `ticket-spec` skill's `references/publication.md` |

Load these owners when entering their phase, not all at once. A shorter workflow summary does not replace its owner's detailed transition. If applicable rules genuinely conflict, identify the conflict instead of silently choosing a permission-expanding interpretation.

## Continuation and Stops

- Perform already authorized analysis, drafting, and corrections within confirmed scope without extra permission rounds. A read-only review does not require starting a new requirements interview or creating artifacts.
- On resume, recover the current phase and recorded evidence before repeating work. Reopen only affected material decisions; an answer to a new question is not by itself confirmation of the revised consolidated understanding. Use the shared interview and ledger transition before changing deliverables.
- Complete a spec-only request with reviewed artifacts and any outstanding approval request. Do not require implementation, executed feature tests, or step acceptance to finish drafting.
- When a skill causes an unexpected pause, extra confirmation, or divergence from the user's request, link the exact entrypoint and owning reference, quote the short relevant instruction, and explain whether it is required or your interpretation. Do not repeat this explanation for every normal grill question.
- Keep chat updates and approval requests concise, with links to detailed artifacts. Preserve required detail in files rather than pasting the whole workspace into chat; fileless quick tasks remain in chat.

## Skill Maintenance Only

For changes to these skills, use [behavioral evaluation cases](evals/spec-workflows.md). Do not load or run that suite while writing an ordinary feature or ticket specification. It tests the skills, not the feature's `TC-*` cases.
