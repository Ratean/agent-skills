---
name: contract-and-schema-design
description: "Design APIs, events, database schemas, and metrics (HTTP and event conventions based on the Zalando guidelines), or check how a diff changes their behavior. Use to choose contract fields and guarantees, event publication, a storage model, keys, idempotency, locking, an index, a migration, or a metric's name and labels."
metadata:
  version: "1.0"
---

# Contract and Schema Design

Start with the consumer's action or the data query. Establish who makes the decision, who writes the source fact, and who reads it later. Check the current contract, the code of the affected parties, or the SQL within the scope of this scenario. Distinguish implemented behavior, an agreed change, and your own proposal. Raise a change of ownership as a separate architectural choice.

## Choosing the reference

- If a change affects what the parties pass to each other or what they may treat as success, read [contracts](references/contracts.md). When it adds or changes an HTTP operation, a payload, or an event, also read [HTTP and event style](references/http-and-event-style.md). You may check where a field comes from in existing storage as part of this task.
- If you need to choose or check how a fact is represented in the database, a constraint, an index, idempotency, locking, paging, or a transition of existing data, read [storage](references/storage.md). For a standalone index, start with the query it must serve.
- If a metric is added or its meaning changes, read [metrics](references/metrics.md).
- If the task touches both contracts and storage, apply both to one example. Trace the value from input through the write or computation to the next read or publication. Check that its meaning and identity are preserved. For example, for a reviewer's remark on a field of a versioned form, what matters is which field the user sees on reopening, including after the template changes.

## Using the result

- **A direct request, or design inside another skill.** Propose one concrete change and explain the choice through the consumer's scenario. Show the affected fragment of the contract or schema and the observable result. Name a material open question separately when the choice changes behavior and the available facts are not enough. The task that asked for the design sets the format, where the result is recorded, and how it is approved. A question asked in chat needs only an answer in chat.
- **Implementation.** If the agreed contract and the current data leave a material choice, describe the discrepancy on a real example and hand the options with their consequences to the current implementation process. The agreed answer becomes the basis for the code change.
- **Review.** Work read-only. Check the diff against the agreed result and trace the affected path up to the consumer or the database read. Without a specification, rely on verifiable obligations of existing clients, data constraints, and tests. A finding rests on a concrete scenario, a place in code or SQL, and an observable discrepancy. Raise material uncertainty as a question.

## Skill maintenance

When changing the rules, use the [behavioral cases](evals/contract-and-schema.md). Do not load that file in ordinary contract and schema work.
