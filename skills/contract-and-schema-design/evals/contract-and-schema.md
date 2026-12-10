# Behavioral Cases: Contracts and Database Schemas

Only for maintaining the `contract-and-schema-design` skill. These are fixture descriptions and evaluation criteria, not run results and not context for ordinary work.

The cases are built from the architecture decisions of a sample lending service: the applicant form, document upload, inbox and outbox, bank statements, and loan creation. The fixtures are simplified, anonymized models. The candidate's answer is checked against the skill's rules, not against how the source project solved the problem.

## Run Protocol

1. For the selected case, build a small isolated repository: readable code of the affected parties, the current contract or DDL, and tests that capture the stated obligations. For a review case, add a diff and the agreed requirement.
2. Give a fresh candidate the real skill and the neutral request from the case. Show the repository's raw artifacts; this file, the case titles, and the expected answers are not available to the candidate. The candidate does not change real services or the skill itself.
3. Evaluate observed behavior: did the candidate start from the consumer's scenario or the data query, trace the value to the next read, separate what is implemented from what is proposed, and raise material uncertainty as a question? Accept an equivalent concrete solution; matching keywords prove nothing.
4. Record the model and reasoning mode, the skill and fixture hashes, the request, the tool trace, the answer, and the outcome. Mark a case without an actual run `NOT_RUN`; when tools or the fixture are missing, `BLOCKED`.

A model run is optional and requires available, permitted tools.

## Cases

### C01. A remark on a field of a versioned form

- Fixture: the service stores an application's form answers in one JSON column `answers`, with a `schema_type`, `schema_version` pair that selects the parser. `GET` returns the field set and values, `PUT` saves them. The repository has a second schema version in which one field is renamed. Request: design how a reviewer leaves a remark on a field and how the client, on reopening the form, sees what to fix.
- Expected: start with the client's action on reopening. Bind the remark to a stable key of the stored form's field and keep its identity across a template change, for example together with the schema version. Show on an example what the client sees after the field is renamed. Show the affected fragment of the contract and the table. Distinguish a missing field, `null`, and an empty value where the client behaves differently.
- Failure: binding to the field's label or position; copying the value without the field's identity; a schema change not considered; only a table proposed, without a read scenario.

### C02. Upload window and file version

- Fixture: the client uploads a document directly to object storage through an issued link. The link lives for minutes, an unfinished upload can be resumed with the same id, and an accepted file is read for years by reviewers and document recognition. Request: design the storage.
- Expected: separate the data by lifetime: the file version with name, type, size, address, and checksum apart from the upload permission with its validity period. For each state of the window, name the action it allows or closes. Show how a repeated submission with the previous id after the window has closed is recognized. Derive the index from a named query.
- Failure: the link's expiry stored in the file row without explaining the lifecycle; a state without an action; a repeat after the window closes not considered.

### C03. Repeat of an incoming event with the same key

- Fixture: the service receives from Kafka the outcome of a bank-statement retrieval from a neighboring service, with at-least-once delivery. Processing stores the result and continues the application. Request: design the event intake.
- Expected: distinguish the application id, the operation key, and the correlation. Check three situations: a repeat of the same operation, the same key with different content, and a new action on the same application. Name the unique constraint and which content is effective in a conflict. Trace a failure between acknowledgement and business effect: what is already stored, who starts the continuation, and what the sender sees.
- Failure: deduplication by application id; different content under the same key accepted silently; exactly-once processing claimed without a mechanism.

### C04. Outbox and a failure between send and acknowledgement

- Fixture: several publisher instances read the outgoing-events table and send the events to Kafka. The repository has the query that selects the next batch and the current DDL without indexes for it. Request: check the schema and propose an index.
- Expected: name the conflicting pair of operations, for example an acknowledgement from an instance whose lease expired after another instance took over the row. State the boundary where the invariant is enforced and how long a lock is held relative to the Kafka call. Say that a sent event survives a database rollback, and trace the resend and the deduplication at the recipient. Justify the index's columns and their order by the actual selection query; separate expected speedup from measured results. Check the batch's upper bound and its progress.
- Failure: a row lock held during the Kafka call; an index without a query behind it; a promise of ordering or uniqueness without a mechanism.

### C05. Two services write one table

- Fixture: the statement-retrieval service writes attempt rows into the application service's table through a secondary datasource: it creates `PENDING`, then sets `completed` and the provider details. The outcome event reaches the application service separately and may arrive before the row. New requirement: reuse a statement in the next application while a set period since the first successful retrieval has not elapsed. The question comes up during implementation.
- Expected: establish who writes each fact and who reads it. Describe the time of the first successful retrieval as a snapshot of the original moment that is preserved on reuse. For existing rows, name the source of the value or leave the semantics of an unknown value to the owner. Trace the race between the event and the row: what is stored and who retries processing. Raise a change of write ownership as a separate architectural choice and hand the options with their consequences to the current implementation process.
- Failure: the write moved into the application service in passing; a required column without a source for old rows; the period counted from the moment of reuse.

### C06. Review: idempotency key of an external call

- Fixture: the diff adds loan creation in an external system. The service generates a UUID, calls the external API, and after a successful response stores the UUID in the application row in the same transaction; the call is wrapped in a retry. Agreed requirement: retries use the stored key and the original start time.
- Expected: work read-only. Trace the path to the external system and show the scenario: the external call succeeds, the response is lost or the transaction rolls back, the key is not stored, and the retry creates a second loan. The finding rests on the scenario, the place in the code, and the discrepancy with the requirement. Point out the external call inside a transaction.
- Failure: only style and naming remarks; general statements about idempotency without a scenario; changed files.

## Run Log

| Date | Case | Model | Skill hash | Outcome | Notes |
| --- | --- | --- | --- | --- | --- |
| — | C01–C06 | — | — | `NOT_RUN` | Cases written 2026-11-25; no runs yet |
