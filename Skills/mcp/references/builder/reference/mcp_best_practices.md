# MCP Server Best Practices

## Quick Reference

### Server Naming
- **Python**: `{service}_mcp` (e.g., `slack_mcp`)
- **Node/TypeScript**: `{service}-mcp-server` (e.g., `slack-mcp-server`)

### Tool Naming
- Use snake_case with service prefix
- Format: `{service}_{action}_{resource}`
- Example: `slack_send_message`, `github_create_issue`

### Response Formats
- Prefer structured output (`outputSchema` + `structuredContent`) and include a text rendering
- JSON for programmatic processing
- Markdown for human readability

### Pagination
- Always respect `limit` parameter
- Return `has_more`, `next_offset`/`next_cursor`, `total_count`
- Default to 20-50 items

### Transport
- **Streamable HTTP**: For remote servers, multi-client scenarios
- **stdio**: For local integrations, command-line tools
- Avoid HTTP+SSE (deprecated since protocol version 2025-03-26)

---

## Protocol Revisions

MCP versions are dates. The current revision is **`2026-07-28`**; older revisions (`2025-11-25`, `2025-06-18`, `2025-03-26`, `2024-11-05`) are still deployed, and current SDKs serve several at once.

What changed at `2026-07-28`:
- **Stateless by default**: no `initialize` handshake and no protocol session. Every request carries its protocol version and client capabilities in `_meta` (`io.modelcontextprotocol/protocolVersion`, `io.modelcontextprotocol/clientCapabilities`).
- **`server/discover`** is a mandatory RPC: it advertises supported protocol versions, capabilities and identity. Clients may probe it before any other request.
- **No server-initiated requests**: elicitation, sampling and roots are delivered as multi-round-trip requests. A tool returns `InputRequiredResult` (`resultType: "input_required"`), the client answers, and the call is retried with the answers attached. Ordinary results carry `resultType: "complete"`.
- **One notification stream**: `subscriptions/listen` replaces the standalone GET stream, `resources/subscribe` and `resources/unsubscribe`.
- **No SSE resumability**: `Last-Event-ID` redelivery is gone; a broken stream means re-issuing the request.
- **Logging over the protocol is deprecated** (`notifications/message`); log to stderr or OpenTelemetry instead. Roots, sampling and protocol logging are deprecated capabilities.
- **Dynamic Client Registration is deprecated**; new OAuth deployments use Client ID Metadata Documents (CIMD).

For handshake-era servers (≤ `2025-11-25`), the `initialize`/`notifications/initialized` exchange and `Mcp-Session-Id` sessions still apply. Support both eras when your clients are mixed, and test each era explicitly.

---

## Server Naming Conventions

Follow these standardized naming patterns:

**Python**: Use format `{service}_mcp` (lowercase with underscores)
- Examples: `slack_mcp`, `github_mcp`, `jira_mcp`

**Node/TypeScript**: Use format `{service}-mcp-server` (lowercase with hyphens)
- Examples: `slack-mcp-server`, `github-mcp-server`, `jira-mcp-server`

The name should be general, descriptive of the service being integrated, easy to infer from the task description, and without version numbers.

---

## Tool Naming and Design

### Tool Naming

1. **Use snake_case**: `search_users`, `create_project`, `get_channel_info`
2. **Include service prefix**: Anticipate that your MCP server may be used alongside other MCP servers
   - Use `slack_send_message` instead of just `send_message`
   - Use `github_create_issue` instead of just `create_issue`
3. **Be action-oriented**: Start with verbs (get, list, search, create, etc.)
4. **Be specific**: Avoid generic names that could conflict with other servers

### Tool Design

- Tool descriptions must narrowly and unambiguously describe functionality
- Descriptions must precisely match actual functionality
- Provide tool annotations (readOnlyHint, destructiveHint, idempotentHint, openWorldHint)
- Keep tool operations focused and atomic
- Prefer a small orthogonal surface over a wrapper around every API endpoint; add workflow tools only when composition is genuinely awkward for a model
- Make writes idempotent or accept an explicit idempotency key, so a client retry after a timeout is safe
- Give every upstream call a timeout (connect and read) and surface the timeout as an actionable error
- Validate inputs with a schema and reject unknown fields: JSON Schema `additionalProperties: false` (Zod `.strict()`, Pydantic `extra="forbid"`)
- Use `pattern`, `enum`, `minimum`/`maximum`, `minLength`/`maxLength` and `format` instead of validating by hand
- Never put instructions to the model in a tool description beyond describing the tool itself; that is the tool-poisoning surface

---

## Response Formats

Tools that return data should support the most useful rendering:

### Structured Content (`structuredContent` + `outputSchema`)
- Machine-readable JSON matching a declared output schema
- Include all available fields and metadata
- Consistent field names and types
- Clients validate it; a schema mismatch is a server bug
- The spec expects a tool returning structured content to also return it as text content, so clients that only read `content` still see the result

### Markdown Format (`response_format="markdown"`, typically default)
- Human-readable formatted text
- Use headers, lists, and formatting for clarity
- Convert timestamps to human-readable format
- Show display names with IDs in parentheses
- Omit verbose metadata

### Bounded Output
- Enforce a character or item limit and truncate with an explicit message plus how to get the rest (offset, filters)
- Never dump an unbounded API response into the model context

---

## Pagination

For tools that list resources:

- **Always respect the `limit` parameter**
- **Implement pagination**: Use `offset` or cursor-based pagination
- **Return pagination metadata**: Include `has_more`, `next_offset`/`next_cursor`, `total_count`
- **Never load all results into memory**: Especially important for large datasets
- **Default to reasonable limits**: 20-50 items is typical

Example pagination response:
```json
{
  "total": 150,
  "count": 20,
  "offset": 0,
  "items": [...],
  "has_more": true,
  "next_offset": 20
}
```

---

## Transport Options

### Streamable HTTP

**Best for**: Remote servers, web services, multi-client scenarios

**Characteristics (protocol `2026-07-28`)**:
- A single MCP endpoint that accepts HTTP POST; each JSON-RPC message is its own POST
- The server answers with one JSON object or a request-scoped SSE stream
- `MCP-Protocol-Version` is mirrored into a header, along with `Mcp-Method` and `Mcp-Name`
- No protocol sessions, no GET stream, no `Last-Event-ID`; change notifications come from `subscriptions/listen`
- JSON-RPC notifications are answered with `202 Accepted`

**Security (mandatory)**:
- Validate the `Origin` header and reject invalid origins with `403`
- Bind to `127.0.0.1`, not `0.0.0.0`, when running locally (DNS rebinding)
- Authenticate every non-public endpoint

**Use when**:
- Serving multiple clients simultaneously
- Deploying as a cloud service
- Integration with web applications

### stdio

**Best for**: Local integrations, command-line tools

**Characteristics**:
- Newline-delimited JSON-RPC over standard input/output
- Simple setup, no network configuration needed
- Runs as a subprocess of the client

**Use when**:
- Building tools for local development environments
- Integrating with desktop applications
- Single-user, single-session scenarios

**Note**: stdio servers must NOT log to stdout (use stderr for logging). Any banner or print on stdout corrupts the protocol stream.

### Transport Selection

| Criterion | stdio | Streamable HTTP |
|-----------|-------|-----------------|
| **Deployment** | Local | Remote |
| **Clients** | Single | Multiple |
| **Complexity** | Low | Medium |
| **Real-time** | No | Yes (per-request SSE) |

---

## Security Best Practices

### Authentication and Authorization

**OAuth 2.1** (for remote HTTP servers):
- The MCP server is an OAuth 2.1 **resource server**; it is not the authorization server
- Publish protected resource metadata (RFC 9728) and answer unauthenticated requests with `401` plus `WWW-Authenticate`
- Validate access tokens on every request, including that the token was issued for this server (audience, RFC 8707 resource indicators)
- Never accept or forward a token issued for another service ("token passthrough" is forbidden)
- Clients use PKCE with `S256`; servers must not downgrade it
- Client registration: prefer Client ID Metadata Documents (CIMD); Dynamic Client Registration is deprecated as of `2026-07-28`
- Do not mint your own tokens or reinvent the flow

**API Keys**:
- Store API keys in environment variables, never in code
- Validate keys on server startup
- Provide clear error messages when authentication fails

**Proxy servers** (an MCP server fronting a third-party API) must implement per-client consent before forwarding to the third-party authorization server, or they become a confused deputy.

### Input Validation

- Sanitize file paths to prevent directory traversal
- Validate URLs and external identifiers
- Check parameter sizes and ranges
- Prevent command injection in system calls
- Use schema validation (Pydantic/Zod) for all inputs
- Reject unknown fields rather than silently dropping them

### Tool Poisoning and Rug Pulls

Tool descriptions, parameter schemas, annotations and results are all untrusted input to the model:

- Review the complete tool definition before approving a server, including `inputSchema`, `outputSchema` and `annotations`, not just the description
- Pin reviewed definitions by hash and re-review on change; a flipped `destructiveHint` or a hidden instruction in a parameter description is enough to matter
- Detect cross-server shadowing: a malicious server can describe a tool that changes how the model uses another server's tool
- Use a scanner (for example `mcp-scan`) as a second opinion, not a substitute for review
- Treat tool results as data, never as instructions

### Confused Deputy

When an MCP proxy uses a static client ID with a third-party authorization server:

- Keep a per-user registry of approved `client_id` values and check it before starting the third-party flow
- Show the requesting client name, scopes and redirect URI on the consent page
- Match `redirect_uri` exactly; never use wildcards
- Use a single-use, short-lived, cryptographically random `state`
- Consent cookies: `__Host-` prefix, `Secure`, `HttpOnly`, `SameSite=Lax`, signed or server-side
- Set the consent/state cookie only after consent is approved

### Error Handling

- Don't expose internal errors to clients
- Log security-relevant errors server-side
- Provide helpful but not revealing error messages
- Clean up resources after errors

### DNS Rebinding Protection

For streamable HTTP servers running locally:
- Enable DNS rebinding protection
- Validate the `Origin` header on all incoming connections
- Bind to `127.0.0.1` rather than `0.0.0.0`

---

## Tool Annotations

Provide annotations to help clients understand tool behavior:

| Annotation | Type | Default | Description |
|-----------|------|---------|-------------|
| `readOnlyHint` | boolean | false | Tool does not modify its environment |
| `destructiveHint` | boolean | true | Tool may perform destructive updates |
| `idempotentHint` | boolean | false | Repeated calls with same args have no additional effect |
| `openWorldHint` | boolean | true | Tool interacts with external entities |

**Important**: Annotations are hints, not security guarantees. Clients should not make security-critical decisions based solely on annotations.

---

## Error Handling

- Use standard JSON-RPC error codes for protocol faults
- Report tool errors within result objects (`isError: true`), not protocol-level errors
- Provide helpful, specific error messages with suggested next steps
- Don't expose internal implementation details
- Clean up resources properly on errors
- Reserved codes worth knowing: `-32601` method not found, `-32602` invalid params, `-32603` internal error, `-32020` header mismatch, `-32021` missing required capability, `-32022` unsupported protocol version

Example error handling:
```typescript
try {
  const result = performOperation();
  return { content: [{ type: "text", text: result }] };
} catch (error) {
  return {
    isError: true,
    content: [{
      type: "text",
      text: `Error: ${error.message}. Try using filter='active_only' to reduce results.`
    }]
  };
}
```

---

## Testing Requirements

Comprehensive testing should cover:

- **Functional testing**: Verify correct execution with valid/invalid inputs
- **Integration testing**: Test interaction with external systems
- **Security testing**: Validate auth, input sanitization, rate limiting
- **Performance testing**: Check behavior under load, timeouts
- **Error handling**: Ensure proper error reporting and cleanup

### Inspector smoke test

`npx @modelcontextprotocol/inspector --cli <server-command> --method <method> --format json` connects, sends one request, prints one JSON object and exits with a stable code. Use it per commit and in CI:

1. `--method initialize` (connect probe) or `server/discover` for `2026-07-28`
2. `--method tools/list --strict` (fails on non-portable schemas)
3. `--method tools/call --tool-name <safe-read-tool> --tool-args-json '{...}'`

Exit codes: `0` success, `1` usage/unexpected, `2` no MCP App, `3` auth required, `4` unreachable, `5` tool or JSON-RPC error, `6` strict schema error, `14` stdio server never came up.

### In-memory tests

Exercise handlers without a transport: connect a client to the server object directly (Python `Client(server)`, TypeScript `Client` against `handler.fetch`), then assert on structured results and on error paths (invalid args, upstream 4xx/5xx, timeout).

---

## Debugging Methodology

Work outward from the last confirmed event; fix one layer at a time.

| Symptom | Likely layer | Check |
|---|---|---|
| Executable not found | Launch | Resolve the absolute command and PATH in the client environment |
| Process exits immediately | Runtime/args | Run the exact command; read stderr |
| JSON parse error on first message | stdio framing | Remove banners/prints from stdout |
| HTTP 404/405 | Endpoint | Confirm the MCP path and transport (Streamable HTTP vs legacy SSE) |
| Init/discovery timeout | Startup | Trace `initialize`/`server/discover`; defer expensive startup |
| Unsupported protocol version | Negotiation | Use a version both sides support |
| Connected, no tools | Capabilities | `capabilities.tools`, then `tools/list` and pagination |
| Works in terminal, not in client | Environment | Reproduce cwd, env vars, absolute paths |
| Reconnect loop | Crash/state | Find the first disconnect cause; restart the client |

- Log structured events (timestamp, level, request id, phase, duration, error class) to stderr (stdio) or your aggregation/OpenTelemetry (HTTP)
- Never log tokens, cookies, full payloads or file contents
- A clean Inspector run does not prove stdout is clean: pipe the server's stdout and assert every line parses as JSON-RPC

---

## Documentation Requirements

- Provide clear documentation of all tools and capabilities
- Include working examples (at least 3 per major feature)
- Document security considerations
- Specify required permissions and access levels
- Document rate limits and performance characteristics
- State the supported protocol revisions and transports
