---
name: api-design
description: "API contract design for HTTP/REST services: resources and naming, status codes, pagination, error envelopes, versioning, filtering/sorting, and idempotency. Use when designing a new endpoint or API surface, reviewing an API contract for consistency, or deciding pagination/versioning/error shapes. Not for using an already-existing API (use web-research/mcp as fits) nor for writing prose documentation (use documentation)."
---

# API Design

Design the contract — resources, verbs, codes, shapes — before implementing endpoints. A contract is a promise other people build against; consistency and predictability beat cleverness.

## 1. Inspect existing conventions first

Read the codebase's current API surface (routes, serializers, tests, any OpenAPI spec) before designing anything new. Match its naming, error shape, pagination style, and versioning scheme. Propose a change to an established convention only with an explicit migration path for existing clients — never silently fork the style.

## 2. Resources and methods

- **Nouns, plural, kebab-case**: `/users`, `/order-items`, `/invoices/{id}/line-items`. No verbs in paths (`/getUsers` is a smell); the HTTP method is the verb.
- **Method semantics**: `GET` safe/read-only, `POST` create or action, `PUT` full replace, `PATCH` partial update, `DELETE` remove. `GET`/`DELETE` never mutate or require a body. Actions that are not CRUD (`POST /orders/{id}/cancel`) are acceptable when they are real domain operations, not disguised getters.
- Nested resources only for true ownership (`/users/{id}/orders`); deep nesting (`/a/{}/b/{}/c/{}`) usually signals a missing flat collection.
- Query params for filtering/sorting/pagination; path params for identity. Dates/times ISO 8601 with offset; IDs opaque to clients (never parseable, never sequential-leaking if that matters).

## 3. Status codes

| Code | Meaning | Not |
|---|---|---|
| 200 | OK, has a body | — |
| 201 | Created (return the resource + `Location`) | — |
| 204 | Success, no body | — |
| 400 | Malformed/invalid request syntax | Validation failures → 422 |
| 401 | Unauthenticated: no/invalid credentials | Authorization failures → 403 |
| 403 | Authenticated but not allowed | Missing auth → 401 |
| 404 | Resource does not exist (or hide existence from unauthorized callers, deliberately) | Wrong method → 405 |
| 409 | Conflict: state conflict, duplicate unique value, optimistic-lock failure | Generic errors |
| 422 | Semantically invalid: fields fail validation (with per-field detail) | Syntax errors → 400 |
| 429 | Rate limited (include `Retry-After`) | — |
| 500/503 | Server error / unavailable (never leak internals) | Client mistakes |

401 vs 403: 401 = "prove who you are", 403 = "I know who you are, and no". 404 vs 422: 404 = the addressed resource isn't there; 422 = it's there (or being created) but the payload fails domain validation.

## 4. Pagination

- **Offset** (`?page=2&limit=50` or `?offset=&limit=`): simple, allows jump-to-page and total counts; unstable under concurrent inserts/deletes and slows at deep offsets. Fine for admin UIs and small/stable sets.
- **Cursor/keyset** (`?cursor=<opaque>&limit=50`, `next_cursor` in the envelope): stable under mutation, scales with an indexed sort key; no random page access, no cheap total count. Default for public APIs, feeds, and anything large or live-updating.
- Always: bounded default and max page size, documented sort stability (tie-breaker on a unique key), and links/cursors in the envelope — not just headers.

## 5. Error envelope

One consistent shape for every error, everywhere:

```json
{ "error": { "code": "validation_failed", "message": "Human-readable summary",
             "details": [ { "field": "email", "issue": "invalid_format" } ],
             "request_id": "req_abc123" } }
```

Machine-readable `code` (stable, documented), human `message`, optional per-field `details`, and a `request_id` correlating to server logs. Never return stack traces, SQL, or framework internals. Success envelopes too: decide once — bare resource vs `{ "data": ... }` wrapper — and never mix both.

## 6. Filtering, sorting, fields

- Filters as query params named after fields (`?status=active&created_after=...`), operators documented (`_gte`, `_after`, comma lists) and applied consistently; unknown filter params are ignored or rejected — pick one, consistently.
- Sorting: `?sort=-created_at,name` (prefix `-` = descending), whitelist of sortable fields, always a deterministic tie-breaker.
- Sparse fieldsets (`?fields=id,name`) only if the API already supports them; partial responses must still include identity fields.

## 7. Versioning and breaking changes

- Strategies: URL prefix (`/v1/`), header/media-type (`Accept: application/vnd.api.v2+json`), or query param (last resort). Pick the one the existing API uses; URL prefix is the most operable.
- A breaking change = removing/renaming a field, narrowing a type, changing semantics of a code or param, tightening validation. Additive changes (new optional fields/params/endpoints) are not breaking.
- Breaking changes ship as a new version with a deprecation window for the old one — never mutate a live version silently.

## 8. Idempotency and safety

Unsafe ops that clients may retry (`POST` creating charges/orders/payments) accept an `Idempotency-Key` header: same key + same payload returns the stored response, same key + different payload is a 409/422. Document the retention window. `PUT`/`DELETE` are idempotent by design; `POST` actions should be safe to re-issue or guard them with state checks (409 on illegal transitions).

## 9. Auth boundaries

Authentication (who) and authorization (what) are enforced **server-side on every endpoint**, independently of what any client hides or sends. 401/403 discipline per §3. Scoped tokens/keys per resource where feasible; never trust client-supplied ownership fields (`user_id` in a body) without checking them against the authenticated principal.

## 10. Contract checklist

- [ ] Resource names plural/kebab; methods match semantics; no verbs-as-paths
- [ ] Status codes per the table, incl. 401≠403 and 404≠422
- [ ] Pagination strategy chosen and bounded; stable sort with tie-breaker
- [ ] One error envelope; one success envelope; `request_id` on errors
- [ ] Filters/sorts whitelisted and consistent; unknown params handled one way
- [ ] Versioning scheme named; breaking-change rule written down
- [ ] Idempotency for retryable unsafe ops; authZ checked server-side
- [ ] Matches existing codebase conventions (or migration path stated)

## Verify, then hand off

Exercise the contract with real requests (`curl` examples) against a running instance, or validate payloads against the schema (OpenAPI/JSON Schema) if no instance exists yet. A contract described in prose but never called is untested — say so. Once the shape is agreed, hand OpenAPI generation and prose docs to `documentation`; consuming a third-party API belongs to `web-research`/`mcp`, not here.

## Gotchas

- Verbs in URLs (`/searchUsers`), singular/plural mixed, camelCase paths: clients copy the inconsistency forever.
- Returning 200 with an error body, or 500 for validation errors: breaks every client's error handling.
- Offset pagination over a mutating list without a tie-breaker: items skipped or duplicated between pages.
- Each endpoint inventing its own error shape: the "helpful" endpoint is the bug.
- Trusting the client for authorization ("the button is hidden") — the API is the boundary.
- Versioning by renaming fields in place: that is a breaking change with no version to roll back to.
- Designing the "ideal" API from scratch when the codebase already has conventions clients depend on (§1).
