# Fast Mode

Part of the `claude-api` skill; routed from `SKILL.md`. Read it only when the topic applies.

## Fast Mode (Quick Reference)

Fast mode runs the same model at up to 2.5x higher output tokens per second, at premium pricing. **Available on Claude Opus 5.5**, at \$8 / \$40 per MTok: on the Claude API and Claude Models on Google Cloud (Anthropic managed), Managed Agents included, and in Messages API requests on Foundry hosted on Azure. Except on Foundry (see below), set `speed: "fast"` as a top-level request parameter (not a header, not in `extra_body`; in Managed Agents, on the agent's model object), no beta flag. **Research preview on Claude Opus 5**, at \$10 / \$50, Claude API and Managed Agents only: in Messages API requests it also needs the **beta** messages endpoint (`client.beta.messages....`) and the beta flag `fast-mode-2026-02-01`, and it needs access (ask your account manager or join the waitlist). Fast mode on Opus 4.8 was removed on 2026-11-30: `speed: "fast"` on it returns an error, as it does on Opus 4.7, and Opus 4.8 itself stays available.

**Claude Fable 5.2 and Claude Mythos 5.2 also support fast mode** (not a research preview) in Messages API requests on the Claude API and Claude Models on Google Cloud, not in Managed Agents, at \$16 / \$80 per MTok: set `speed: "fast"` on a plain Messages request, no beta flag needed, though a request that sends the flag still works. On Foundry use a `-fast` deployment instead.

**On Microsoft Foundry, fast mode is a separate model**: send requests to a `claude-opus-5-5-fast` deployment (hosted on Azure) or, where offered, a `claude-fable-5-2-fast` or `claude-mythos-5-2-fast` deployment (hosted on Anthropic), and leave out `speed`: a request that sets it on a deployment of the model without `-fast` returns an error. To fall back to standard speed there, retry on a deployment of the model without `-fast`. For other models and platforms, fetch the page in the **Fast Mode** row in `shared/live-sources.md`.

```python
client.messages.create(
    model="claude-opus-5-5", max_tokens=4096,
    speed="fast",
    messages=[...],
)
```

| Language | Beta flag (research preview) | Speed parameter |
|---|---|---|
| Python | `betas=["fast-mode-2026-02-01"]` | `speed="fast"` |
| TypeScript / Ruby | `betas: ["fast-mode-2026-02-01"]` | `speed: "fast"` |
| Go | `[]anthropic.AnthropicBeta{anthropic.AnthropicBetaFastMode2026_02_01}` | `Speed: anthropic.BetaMessageNewParamsSpeedFast` (on the non-beta endpoint: `anthropic.MessageNewParamsSpeedFast`) |
| Java | `.addBeta(AnthropicBeta.FAST_MODE_2026_02_01)` | `.speed(MessageCreateParams.Speed.FAST)` |
| C# | `Betas = ["fast-mode-2026-02-01"]` | `Speed = Speed.Fast` (`Anthropic.Models.Beta.Messages`; on the non-beta endpoint: `Anthropic.Models.Messages`) |
| PHP | `betas: ['fast-mode-2026-02-01']` | `speed: 'fast'` |
| cURL | `anthropic-beta: fast-mode-2026-02-01` header | `"speed": "fast"` in body |

`response.usage.speed` reports which speed was used. Fast mode has its own rate limit separate from standard rate limits; on 429, either retry after the `retry-after` delay or drop `speed` and fall back to standard (note: switching speed invalidates prompt cache). Not available with Batch API or Priority Tier; platforms differ by model.

**Priority Tier is not supported on every current model.** It is supported on Claude Fable 5, Opus 4.8, and the older current models, but Claude Opus 5.5, Claude Opus 5, Claude Sonnet 5, Claude Sonnet 5.5, Claude Haiku 5.5, Fable 5.2 / 5.1, Mythos 5.2 / 5.1 / 5, and Mythos Preview are excluded - a Priority Tier request naming one of them fails validation.
