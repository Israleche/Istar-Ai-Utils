# Let an Agent Build Your Blog — Local Notes

- Upstream: [trebaud/let-an-agent-build-your-blog](https://github.com/trebaud/let-an-agent-build-your-blog)
- Pinned source commit: `f6324dcb4841e4f6844c1e5100c542f0aa81331b` (2026-11-26)
- License: MIT; see the included `LICENSE`.
- Purpose: a complete static blog generator structured to keep content, build
  engine, and agent-editable presentation separate.

## Run

Requires Bun 1.x. Follow the upstream README:

```sh
bun install
bun run dev
```

The upstream quick-start command can also scaffold a fresh site with
`bunx let-an-agent-build-your-blog my-blog`. Its customization instructions in
`.agents/` and `.claude/` are upstream project content, not instructions for
this repository or the agent performing unrelated tasks.

## Reuse notes

The sample theme gallery includes large GIF/PNG previews. The sample layout
loads Bamboo CSS from `unpkg.com`; the optional analytics snippet is disabled
unless its two configuration fields are populated. The CLI can fetch selected
theme archives from GitHub when generating a site. Review those network
dependencies and bundled assets before using the generator in a constrained or
offline environment. Dependencies are not vendored.

The local Bun launcher in this environment did not execute, so this snapshot
has not been built or smoke-tested here.
