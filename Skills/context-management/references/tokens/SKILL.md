---
name: token-optimizer
description: Reduce unnecessary context and output when the user asks to save tokens or when a large task is becoming difficult to track.
---

> Hub-distilled summary: the full version lives outside this hub. What follows is the part an agent can apply locally.

## Progressive disclosure

List files and targeted matches first, then read only the relevant sections. Batch independent read-only lookups. Summarize completed decisions and current blockers in a few concrete points. Keep reports proportional to the task.

Do not omit evidence, citations, required context, or the verification needed to make a result understandable. Do not change the user's model or memory settings as a token-saving measure.

## Budget the window

The window is a limit, not a target: accuracy falls as length and distractors grow. Plan for a working budget well below the maximum and give each segment a cap.

| Segment | Posture | Policy at the cap |
|---|---|---|
| Instructions and user constraints | Protected | Never cut; stop and report if they do not fit |
| Tool schemas | Mostly protected | Load only tools callable this turn |
| Retrieved context | Bounded, ranked | Drop lowest-ranked chunks first |
| History | Compactable | Summarize older turns, keep recent turns verbatim |
| Tool outputs | Most spillable | Clear old re-fetchable bodies, keep the call record |
| Output reserve and headroom | Protected | Never spend it on input clutter |

## Eviction order

When over budget, cut in this order:

1. Bulky old tool output that can be fetched again.
2. Older history, summarized first if it holds decisions.
3. Lowest-ranked retrieved chunks.
4. Less relevant memory entries.
5. Recent turns, only as a last resort.

Never cut instructions, the current request or constraints the user stated. If those do not fit, stop and report it instead of silently dropping them.

## Cheap habits

- Cap tool results at the source: head/tail with an explicit elision marker, or a summary plus how to fetch more.
- Put critical content at the start or end of a long prompt; the middle is read least reliably.
- Keep a stable prefix for prompt caching and do not reorder it between calls.
- Prefer a short retrieval of good passages over stuffing a mediocre whole.
- Output: answer at the length the task needs - no restated plan, no repeated question, no filler status.
