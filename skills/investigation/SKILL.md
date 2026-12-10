---
name: investigation
description: "Diagnose how a running system actually behaves from runtime and data evidence: production incidents, unexpected errors or volumes, who calls an endpoint or produces to a topic, latency, metric values, and data questions answered with SQL. Not for writing new features or reviewing a diff."
metadata:
  version: "1.0"
---

# Investigation

Answer a question about the running system with evidence. Code shows what can happen; logs, traces, events, deployment records, and data show what did happen. Keep the two apart in every conclusion.

## Evidence rules

- Treat code as evidence of current behavior, not as the approved business contract. For fallback, skipped, recovery, or optional-stage behavior, establish separately what the code does, why the branch is reached in the observed flow, and whether that stage is mandatory for it.
- Code reachability or the existence of a controller does not prove production use. Business fields such as a channel or creation origin do not identify a later HTTP caller.
- If you have access to logs, traces, events, scheduler logs, or deployment records, start from them. When the user says the evidence is already prepared (a saved query, a log index, a time range), work in exactly that context unless the visible evidence disproves it.
- Mark every statement as confirmed, inferred, or unresolved. When evidence is unavailable, state the confirmed boundary and leave the rest unresolved.
- Keep conclusions inside the question's flow, endpoint, topic, and data source. The same public error message may come from endpoints that read different sources; a fix proven for one path says nothing about another.

## Who calls this

- Build a caller matrix from runtime evidence: each caller with its entry point, marked active, deprecated, or unresolved. Exclude confirmed-deprecated chains even when they reach the same shared code. Recommend changes only for confirmed-active paths.
- For a messaging question, pin the exact topic first and build an explicit producer and consumer map. A service that only consumes the named topic cannot explain its ingress volume, even if it publishes heavily to a later topic in the same flow. Do not use downstream jobs or database counts as causal evidence before the map exists.

## Latency and failures

- Trace latency through the producer, topic and key, listener, state change, next publication, error propagation, retry and dead-letter handling, and the fallback schedule. Timeout-shaped buckets are a reason to inspect retry and acknowledgement behavior, not proof that the initial caller was slow.
- Distinguish inbound loss, a listener processing failure, a validation drop, and successful handling followed by a failed asynchronous publication.
- Before treating a missing row as a failed stage, trace the flow's persistence lifecycle: absence is an error only when the row must already exist at that point.
- When runtime logs contradict a local change, establish what is deployed: the image digest or commit, the CI build input, and the artifact inside that image. A local build or test run proves nothing about the deployment.

## Metric values

- Read the metric's implementation and reproduce its exact start timestamp, end timestamp, and dashboard filters. Label any other boundary as a comparison, never as a silent substitute.
- A dashboard time range selects when observations were recorded, not when their source entities were created. Filter the data cohort by the persisted end or completion event that triggers the recording, then compute the duration from the metric's start timestamp. Use the entity's creation time only as a separate age dimension.

## Data and SQL

If you have database access:

- Production and read-only diagnostics are `SELECT` only: no temporary objects, variables, DDL, mutations, or indexes without explicit permission.
- Make every SQL block independently executable, with its own CTE chain.
- Before filtering by a business status, query the actual persisted values and use that exact literal. Do not translate an API or UI label into a presumed stored value.
- Establish the counting grain before aggregating: collapse one-to-many children to the requested parent grain, choose the cohort timestamp explicitly, and keep attributes bound to the same deterministically ranked row as the selected minimum or maximum.
- Verify every physical column through the entity mapping, a migration, or a read-only schema probe before using it. When reconstructing history, trace every writer; a surviving flag proves something only if its provenance is exclusive, otherwise it is a candidate signal.
- Measure payload cost through the real large-column read path; a fast indexed count proves only the cost of locating rows. Validate one bounded time slice before running a long diagnostic.
- Write recovery SQL only with explicit approval. It uses existing tables and data-only statements, derives the affected cohort from the incident window and signature, keeps safety and idempotency guards, prefers one bounded atomic statement that re-arms records the existing job can resume, and returns the business identifiers it changed.

## Report

Answer the question first, then give the evidence behind each claim, then what stays unresolved and which evidence would settle it. Keep diagnostics in the artifact and format the user asked for.
