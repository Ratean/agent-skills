# API and Event Contracts

This file covers what a contract means and guarantees. For wire conventions (names, status codes, errors, pagination, versioning, event metadata), apply [HTTP and event style](http-and-event-style.md).

## What the consumer needs

Start with the action the consumer must perform with the result. For a new field, state its meaning, its source, and the decision that depends on it. Where a snapshot as of the event is required, define that moment and the snapshot's owner. Where a reference is enough, check that the recipient may read the data through its owner and can do so in time.

Two consumers of one entity may see different representations. To upload a document, the client needs to know the current action; to check the document, an employee may need its version history. Bind each representation to its scenario. In an integration with an external API, account separately for the provider's documented contract and your own representation for the client.

Choose names and types by business meaning. Pin down units, allowed values, and whether a field is required wherever behavior depends on them. Absent and `null` mean the same; distinguish them only in a JSON Merge Patch request. Check an empty value separately when the consumer treats it differently. Show a minimal exchange example that makes the difference visible. For a public limit, state what work it bounds.

Model a closed value as an enum whose values match the approved business language; do not invent lifecycle words. When the contract shows the set only through examples, propose exactly the evidenced values plus an explicit unknown for unrecognized input, not a padded set of plausible values. The enum parses its own wire value and maps unrecognized input to `UNKNOWN` (a reader-side value that is never sent), or rejects it when the contract requires, as the project's code rules describe (for JVM services, the [Java and Kotlin code rules](../../java-kotlin-development/SKILL.md#contracts-events-and-lifecycle)). Reuse a canonical shared event envelope unchanged, with its common fields and header semantics, and vary only the typed event type and data. Keep shared context at the top level; each handler validates the nullable fields it needs. In a command or an HTTP response, do not add data the consumer can restore from an existing id and its authoritative source. A data change event is the exception: it carries the complete current state of the entity, as the [style rules](http-and-event-style.md#events) describe.

## What the operation guarantees

For HTTP or RPC, pin down the action, the input, and the observable outcome. Distinguish an expected business branch, an input error, and a technical failure, and show how each is expressed in the adopted transport model. If the response only confirms that the request was accepted for processing, state how the consumer learns that processing finished, when its scenario needs that.

For a command, event, or callback, establish the sender, the recipient, and the fact the parties agreed on. Where a repeat is possible, distinguish the entity id, the operation key, and the correlation. The operation key is the producer's stable business identity; topic, partition, and offset identify a delivery, not the event. Check a repeat of the same operation, a content conflict under the same key, and a new action on the same entity. If acknowledgement and business effect are separate, trace a failure between them: name what is already stored, who starts the continuation, and what the recipient sees.

## Publication and lifecycle

Determine the outcome, persist the state, then publish. A non-transactional orchestrator runs a dedicated transactional state change and publishes after it returns successfully: persist, return, publish. Do not hide a required transition in an opaque transactional listener. Route every entry point through that orchestrator so publication is neither omitted nor duplicated. On the fast path, publish the in-memory typed result that was just persisted; reload the stored result only after a send failure, a restart, or for scheduled recovery.

If completion is durable but advancement was lost, resume from the persisted state without replaying the completion writes. Reuse existing durable results before adding an outbox; add storage only where a flow lacks a durable result. Replay of a completed stage is idempotent: when the stage and the aggregate are already complete, leave payloads untouched and advance only if the aggregate is still positioned at that stage. A terminal failure already delivered by the authoritative inbox completes its obligation; duplicates stay no-ops without a separate replay command.

Persist terminal completion only after every required mapping, external object, and field is durably materialized. Keep the provider outcome, a retryable materialization claim, and terminal completion as separate states, so that replay resumes incomplete work instead of suppressing it.

## Activating a route

Producer code and a `${ENV:default}` configuration do not prove a deployable route. Before activating a dormant route, verify the topic resolved in each environment, the broker topic, a deployed and subscribed consumer, ACLs, the payload contract, acknowledgement, retry and dead-letter handling, and idempotency after partial persistence. While any of these is unresolved, ask for the real contract, or use an already proven path after business approval. When the producer's event type is authoritative, diagnose malformed events or fix the producer instead of silently changing routing precedence.

## Parallel providers

Before calling one provider a fallback for another, confirm start concurrency, the winner policy, timeouts, late results, all-failed behavior, and idempotency. When latency matters and the providers are independent, call them in parallel. Persist each provider's actual outcome independently: a late success stays completed, and winner selection decides downstream publication, not the truth of an attempt. Race-safe coordination and winner selection belong to the coordinator; payload projection and result-field mapping stay with the service that owns the state. Do not store technical modes, attempt ids, or rollout markers in business fields such as a channel; route by explicit authoritative discriminators.

## Changing an existing exchange

Compare the old and new example on the affected path. Trace every sending and reading variant in use, including active legacy formats. Before removing enrichment from an intermediate object, trace all its consumers, including later events, notifications, and side effects; the immediate HTTP contract is not the whole usage boundary. With separate releases, check the version combinations that will meet and the order of the transition. The result must let the owner of each consumer say what it will send or receive and what action it can take.
