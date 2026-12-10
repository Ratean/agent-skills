# HTTP and Event Style

Wire conventions for HTTP APIs and events. The baseline is the [Zalando RESTful API and Event Guidelines](https://opensource.zalando.com/restful-api-guidelines/); numbers in brackets point to its rules. This file lists only where this skill set follows, narrows, or departs from it. For anything not covered here (data formats, headers, caching, rate limits, money, and the rest), follow the guidelines.

## Which convention wins

1. An established convention of the project or the API being changed wins, even where it differs from this file: field case, error format, versioning scheme, envelope. Do not mix styles inside one API. Changing an established convention is a separate decision for the user.
2. For a new API, or a project without a consistent convention, apply this file and then the guidelines.
3. Record a deliberate departure next to the contract it affects.

## Deliberate departures from the guidelines

- **Names.** JSON property names and query parameters use `camelCase` (`createdAt`, `customerId`, `pageSize`), not `snake_case` [118, 130]. Enum values stay `UPPER_SNAKE_CASE` [240]. Path segments stay `kebab-case`, plural, and verb-free [129, 134, 141].
- **Versioning.** A new API carries its major version in the path, such as `/v1/orders` [departs from 113–115]. A compatible change keeps the version; only a breaking change that cannot be avoided gets a new major version, and the old one stays until its consumers have moved.
- **No mandatory OpenAPI file.** The contract lives where the project keeps it: the specification, the code, or an existing OpenAPI document [departs from 100, 101]. If the project has an OpenAPI document, keep it in sync with the change.

## Reading input: tolerant reader

- Ignore unknown fields in requests, responses, and events; never fail on them [108; departs from 109]. A consumer must keep working when the producer adds a field.
- An unknown enum value maps to the reader's own `UNKNOWN` or is rejected where the contract requires it. `UNKNOWN` exists only on the reading side and is never sent. A producer that expects to add values declares the enum as extensible [112].

## Payload

- Absent and `null` mean the same thing [123]. Distinguish them only in a JSON Merge Patch request, where `null` deletes a field.
- A boolean is never `null`; when a third state exists, use an enum [122]. An empty list is `[]`, not `null` [124].
- Name a timestamp with the suffix `At` (`createdAt`) and use RFC 3339 date-time; a calendar date uses `date` [169, 235, 255].
- The top level of a request and a response body is an object, not an array, so it can grow [110].

## HTTP operations

- Use the methods by their HTTP meaning: `GET` and `HEAD` are safe, `PUT` and `DELETE` idempotent [148, 149]. `POST` creates in a collection and returns `201` with `Location`; `PATCH` changes part of a resource.
- Model actions as resources instead of verbs in the path [138, 141].
- When a retried `POST` must not create twice, use a business key or an `Idempotency-Key` header [229–231]. A repeat of the same operation returns the original result; a different payload under the same key returns `409`.
- Long work returns `202` with a resource the client can poll; never `204` or `404` for pending work [253].

## Status codes and errors

- Use the most specific standard code [220, 243]: `400` for invalid input (not `422`), `404` for a missing resource, `409` for a state conflict, `412` for a failed `If-Match`, `429` with `Retry-After` for rate limiting.
- For a new API, return errors as Problem JSON (`application/problem+json`, RFC 9457) with `type`, `title`, `status`, and `detail` [176]. An existing API keeps its error format.
- Never expose stack traces or internal class names [177].
- Map business outcomes to codes only at the HTTP boundary, as the [code rules](../../java-kotlin-development/SKILL.md) describe.

## Pagination

- Paginate any list that can grow [159]. Prefer an opaque cursor over an offset; the client never builds or parses a cursor [160].
- Return the items with a link or cursor to the next page; omit the total count unless a consumer needs it [248, 254].
- Back a cursor with keyset paging in storage, as [storage](storage.md) describes.

## Compatibility

- Never break an existing consumer [106]. Compatible: adding an optional field, adding an endpoint, adding a value to an extensible enum. Breaking: removing or renaming a field, making a field required, changing a type or a meaning, adding a value to a closed enum.
- Mark a deprecated operation or field in the contract and tell its consumers before removal [185–189].

## Events

An event follows the same payload rules as HTTP. In addition:

- **Metadata.** Every event carries an event id that is unique and stays the same when the same event is sent again, the time the business fact occurred, the event type, and the schema version [247, 211]. If the project already has an envelope, reuse it unchanged.
- **Two kinds** [198, 201, 202]:
  - a business event records a step of a process ("payment captured") and carries the new facts of that step;
  - a data change event records that an entity was created, updated, or deleted and carries the **complete current state** of the entity with its id, not only the changed fields or a reference to fetch it.
- **Order.** Choose the partition key by entity id so events of one entity stay in order; never partition by event id or time [204, 242]. Give the consumer what it needs to detect stale data: the entity version or an ordering field [203, 212].
- **Consumers** tolerate duplicates by deduplicating on the event id or the business key, and tolerate reordering by comparing versions [214, 212].
- **Schema changes** follow the compatibility rules above; a breaking change gets a new event type version [209, 246].
- Do not put sensitive data in an event unless a consumer needs it [200].
