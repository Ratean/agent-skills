# Metrics

A metric is a contract with the dashboards and alerts that read it. Start from the operational question and the decision the metric supports.

## What to measure

Add a metric only when it is actionable and no existing metric answers the question. Reuse platform and SDK counters and timers when they do. A persisted poison record plus an error log is enough unless an alert, threshold, or dashboard needs a dedicated metric. Exact uniqueness across instances requires centralized state; without it, emit only a local repeat signal and use existing counters as denominators.

Name a metric after the measured event or value, not after the service; service identity belongs to deployment, scrape, or dashboard labels. A counter names the counted business event, and its unit (attempt, operation, or completed event) is fixed before the increments are placed.

## Labels

Bound label values to an approved set plus `other` or `unknown`. Derive semantic labels, such as a product, from stable ids or markers, and test aliases and substring false positives. Derive a request-wide classification from the complete authoritative set, not from the item selected as the maximum or minimum.

## Time boundaries

Establish the flow-specific start event before adding a timestamp; do not infer it from a generic status transition. A duration whose end is a persisted timestamp is skipped when that timestamp is missing; do not substitute the current time. Independent counters of the same event may still be recorded. When `save(...)` creates the timestamp a metric uses, record from the returned entity. Write timing fields in the creation or update branch that already owns persistence, without an extra outer save or a public timestamp mutator.

## Fallback logs

When a label or value falls back, log the metric, label, source, path, bounded raw value, chosen fallback, and reason, never the full payload.

Reproducing or explaining the values a metric reports is covered by [investigation](../../investigation/SKILL.md).
