---
name: api-design
description: "API contract design for HTTP/REST services: resources and naming, status codes, pagination, error envelopes, versioning, filtering/sorting, and idempotency. Use when designing a new endpoint or API surface, reviewing an API contract for consistency, or deciding pagination/versioning/error shapes. Not for using an already-existing API (use web-research/mcp as fits) nor for writing prose documentation (use documentation)."
---

# API Design

Design the contract — resources, verbs, codes, shapes — before implementing endpoints. A contract is a promise other people build against; consistency and predictability beat cleverness. The HTTP semantics referenced below are RFC 9110 (semantics) and RFC 9111 (caching); the error format is RFC 9457 (Problem Details).

## 1. Inspect existing conventions first

Read the codebase's current API surface (routes, serializers, tests, any OpenAPI spec) before designing anything new. Match its naming, error shape, pagination style, and versioning scheme. Propose a change to an established convention only with an explicit migration path for existing clients — never silently fork the style.

## 2. Resources and methods

- **Nouns, plural, kebab-case**: `/users`, `/order-items`, `/invoices/{id}/line-items`. No verbs in paths (`/getUsers` is a smell); the HTTP method is the verb.
- **Method semantics (RFC 9110)**: `GET`/`HEAD` safe; `GET`/`PUT`/`DELETE` idempotent; `POST`/`PATCH` are not, so they need idempotency handling (§8). `PUT` full replace, `PATCH` partial update, `DELETE` remove. `GET`/`DELETE` never require a body.
- **Conditional writes**: protect updates with `ETag` + `If-Match` (412 on mismatch, 428 when the header is required), not last-write-wins.
- Actions that are not CRUD (`POST /orders/{id}/cancel`) are acceptable when they are real domain operations, not disguised getters.
- Nested resources only for true ownership (`/users/{id}/orders`); deep nesting (`/a/{}/b/{}/c/{}`) usually signals a missing flat collection.
- Query params for filtering/sorting/pagination; path params for identity. Dates/times ISO 8601 with offset; IDs opaque to clients (never parseable, never sequential-leaking if that matters).

## 3. Status codes

| Code | Use | Not |
|---|---|---|
| 200 / 204 | OK with body / success without body | 200 wrapping an error |
| 201 | Created — return the resource and a `Location` | — |
| 202 | Accepted for async work — return a job resource | Pretending work finished |
| 400 | Malformed syntax, unparseable body | Field validation → 422 |
| 401 | No/invalid credentials; add `WWW-Authenticate` | Authorization failures → 403 |
| 403 | Authenticated but not allowed | Missing auth → 401 |
| 404 | Resource absent (or deliberately hidden from unauthorized callers) | Wrong method → 405 |
| 405 | Method not allowed; send `Allow` | — |
| 409 | State conflict, duplicate unique value, optimistic-lock failure | Generic catch-all |
| 410 | Existed and is permanently gone | Never existed → 404 |
| 412 / 428 | `If-Match` failed / precondition required (lost-update guard) | — |
| 415 | Unsupported request media type | Validation → 422 |
| 422 | Well-formed but semantically invalid (with per-field detail) | Syntax errors → 400 |
| 429 | Rate limited; send `Retry-After` | — |
| 500 / 503 | Server error / unavailable; never leak internals | Client mistakes |

401 vs 403: 401 = "prove who you are"; 403 = "I know who you are, and no". 404 vs 410 vs 422: 404 = not there; 410 = was there, gone for good; 422 = addressed resource (or payload) is well-formed but fails domain validation. 409 vs 422: 409 = conflicts with current state; 422 = the payload itself is invalid.

## 4. Errors: RFC 9457 Problem Details

One error shape everywhere, served as `application/problem+json`:

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json

{
  "type": "https://api.example.com/problems/validation-error",
  "title": "Validation failed",
  "status": 422,
  "detail": "The request body contains invalid fields.",
  "instance": "/requests/req_abc123",
  "errors": [{ "pointer": "#/email", "detail": "invalid format" }]
}
```

`type` is a stable URI identifying the problem class (documents it); `title` is stable per type; `status` mirrors the HTTP status; `detail` is occurrence-specific; `instance` identifies this occurrence (request id). Extension members (`errors`, `request_id`) are allowed and encouraged for per-field detail. Never return stack traces, SQL, or framework internals. Success envelope: decide once — bare resource vs `{ "data": ... }` wrapper — and never mix both.

## 5. Pagination

- **Offset** (`?page=2&limit=50` or `?offset=&limit=`): simple, allows jump-to-page and total counts; unstable under concurrent inserts/deletes and slows at deep offsets. Fine for admin UIs and small/stable sets.
- **Cursor/keyset** (`?cursor=<opaque>&limit=50`, `next_cursor` in the envelope): stable under mutation, scales with an indexed sort key; no random page access, no cheap total count. Default for public APIs, feeds, and anything large or live-updating.
- Always: bounded default and max page size, documented sort stability (tie-breaker on a unique key), opaque cursors (encode sort key + tie-breaker; sign them if tampering matters), and links/cursors in the envelope — not just headers.

## 6. Filtering, sorting, fields

- Filters as query params named after fields (`?status=active&created_after=...`), operators documented (`_gte`, `_after`, comma lists) and applied consistently; unknown filter params are ignored or rejected — pick one, consistently.
- Sorting: `?sort=-created_at,name` (prefix `-` = descending), whitelist of sortable fields, always a deterministic tie-breaker.
- Sparse fieldsets (`?fields=id,name`) only if the API already supports them; partial responses must still include identity fields.

## 7. Versioning and breaking changes

- Strategies: URL prefix (`/v1/`), header/media-type (`Accept: application/vnd.api.v2+json`), or query param (last resort). Pick the one the existing API uses; URL prefix is the most operable.
- **Breaking**: removing/renaming a field, narrowing a type, changing a status code or param semantics, tightening validation, making an optional input required. **Not breaking**: new optional fields/params/endpoints, new enum values only if clients tolerate unknown values.
- Breaking changes ship as a new version with a deprecation window for the old one (`Deprecation`/`Sunset` headers plus a changelog) — never mutate a live version silently.

## 8. Idempotency keys

Unsafe ops that clients may retry (`POST` creating charges/orders/payments) accept an `Idempotency-Key` header, following the IETF HTTPAPI draft `draft-ietf-httpapi-idempotency-key-header` (revision -09 as of Nov 2026; still an Internet-Draft, not an RFC — treat it as shared vocabulary, not a finished contract). Key is a structured-field string; UUIDs or similar random IDs are recommended. Semantics: same key + same payload → replay the stored response; same key + different payload fingerprint → reject (409/422) and never replay the old response; missing key where required → 400 with a link to docs. Document the retention window (e.g. 24 h) and the scope of the key (per account, per endpoint). `PUT`/`DELETE` are idempotent by design; `POST` actions should be safe to re-issue or guarded by state checks (409 on illegal transitions).

## 9. AuthN vs authZ

Authentication (who) and authorization (what) are enforced **server-side on every endpoint**, independently of what any client hides or sends. 401/403 discipline per §3. Object-level authorization is the #1 API risk (OWASP API Security Top 10:2023, API1 BOLA): every client-supplied id (path, query, body, header) must be checked against the authenticated principal before returning or mutating that object. Never trust client-supplied ownership fields (`user_id`, `tenant_id`, `role`). Scoped tokens/keys per resource where feasible; prefer policy checks in the data-access layer over scattered `if` statements; test with two tenants (A's token on B's id must fail).

## 10. Rate limiting

Advertise limits and their window (per key/IP/tenant), return 429 with `Retry-After` (seconds or HTTP date) when exceeded, and `RateLimit-*` header fields if you implement the IETF draft. Never silently drop requests. Limits are a product decision: document them and the burst allowance. For expensive endpoints, consider quotas per token rather than per IP.

## 11. Contract-first workflow (OpenAPI)

Write or edit the spec before code: OpenAPI 3.1+ aligns with JSON Schema 2020-12 (3.2 is the latest line, 3.1 is the most widely supported by tooling — pick what your generators support). Lint the spec (e.g. Spectral) in CI, generate server stubs/clients from it, and contract-test the implementation against it. Validate runtime payloads with the same schema you publish: keep one source of truth (JSON Schema at the edge, or Zod 4 schemas converted natively via `z.toJSONSchema()`), and never let the spec drift from the handlers. Examples in the spec double as fixtures.

## 12. REST vs GraphQL vs gRPC

| Style | Pick when | Costs |
|---|---|---|
| REST (HTTP+JSON, OpenAPI) | Public/partner APIs, CRUD resources, caching, broad clients | Chatter, over/under-fetching |
| GraphQL | Clients shape their own reads over a connected graph; BFF/mobile aggregating many resources | Depth/complexity limits, per-field authZ, N+1, caching is harder |
| gRPC (protobuf) | Internal service-to-service, streaming, low latency, strict typed contracts | Browser access via proxy, less inspectable, schema-evolution discipline |

## 13. Contract checklist

- [ ] Resource names plural/kebab; methods match semantics; no verbs-as-paths
- [ ] Status codes per the table, incl. 401≠403, 404≠410≠422, 409 for conflicts
- [ ] Errors are `application/problem+json` with stable `type` URIs and `instance`
- [ ] Pagination strategy chosen and bounded; stable sort with tie-breaker
- [ ] One success envelope; no mixed shapes
- [ ] Filters/sorts whitelisted and consistent; unknown params handled one way
- [ ] Versioning scheme named; breaking-change rule written down
- [ ] Idempotency for retryable unsafe ops; retention documented
- [ ] Object-level authZ checked server-side for every client-supplied id
- [ ] Rate limits documented; 429 + `Retry-After` implemented
- [ ] OpenAPI spec lints clean and matches the implementation
- [ ] Matches existing codebase conventions (or migration path stated)

## Verify, then hand off

Exercise the contract with real requests (`curl` examples) against a running instance, or validate payloads against the schema (OpenAPI/JSON Schema) if no instance exists yet. A contract described in prose but never called is untested — say so. Once the shape is agreed, hand prose docs and publication to `documentation`; consuming a third-party API belongs to `web-research`/`mcp`, not here.

## Gotchas

- Verbs in URLs (`/searchUsers`), singular/plural mixed, camelCase paths: clients copy the inconsistency forever.
- Returning 200 with an error body, or 500 for validation errors: breaks every client's error handling.
- 403 where 404 was deliberate (or vice versa) without writing down the policy: information leakage or confusing clients.
- Offset pagination over a mutating list without a tie-breaker: items skipped or duplicated between pages.
- Each endpoint inventing its own error shape: the "helpful" endpoint is the bug.
- Trusting the client for authorization ("the button is hidden") — the API is the boundary.
- Versioning by renaming fields in place: that is a breaking change with no version to roll back to.
- Designing the "ideal" API from scratch when the codebase already has conventions clients depend on (§1).
