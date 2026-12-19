---
name: wide-research
description: Research a topic across several independent sources and synthesize evidence, disagreements, and citations; use for deep dives or broad comparisons.
---

> Hub-distilled summary — kept deliberately short; full version lives outside this hub. The parent web-research skill covers the general workflow; this file adds what matters when the answer must combine many sources.

## Plan the fan-out

- Restate the question with scope and the decision it feeds.
- Split it into mutually exclusive angles (3-5 by default): the entity, the counter-claim, the recent development, the primary source likely to exist, and "who benefits from this claim" when the topic is contested.
- One angle per parallel worker when subagents are available; otherwise run the angles as parallel query batches.
- Write the angle list down: it is the plan and later the report's methodology section.

## Source ladder and evidence table

Prefer the closest source to the fact (see the parent's source table) and log every usable finding immediately, with the quote:

| # | Claim | Source (tier) | Date | Quote / figure | Independent of |
|---|---|---|---|---|---|
| E1 | ... | URL (1) | 2025-03 | "exact sentence" | - |

- "Independent of" records whether two findings rest on the same underlying source (same press release, survey, or dataset). If they do, they count as one.
- Extract numeric claims with units, sample, and population; drop any number you cannot trace to its origin.
- Follow a "statistic quoted in ten blogs" one hop back before using it.

## Confidence ladder

| Level | Criteria | Wording |
|---|---|---|
| High | 2+ independent tier 1-2 sources agree, recent, no credible contradiction | "X is…" |
| Moderate | one tier 1 source, or several tier 3 agree | "X appears to…, based on…" |
| Low | single tier 3 source, old data, or sources conflict | "One report suggests… (unverified)" |
| Unknown | searched, not found | "No public data found on…" |

Downgrade one level when the source has a commercial interest, the data is older than the relevant version, the sample is tiny, or you could not open the original. Never upgrade by repetition.

## Reconcile before writing

- Group findings by claim, not by source, and deduplicate URLs.
- When sources conflict: same thing measured (version, workload, definition, region)? → more recent, more primary, more transparent method → if unresolved, present both and the evidence that would settle it.
- Steel-man the losing side once; if it survives, demote the claim.
- Never round "one blog said" up to "it is known".

## Report skeleton

1. Question and scope, with assumptions stated.
2. Answer first: the conclusion in 1-3 sentences with its confidence.
3. Findings by section, each with inline citations and dates; a confidence label on key claims.
4. Disagreements: both positions, sources, and why they differ.
5. Gaps and limits: angles that failed, sources not found, what would change the answer.
6. Search trail: angles run, queries, sources read.
7. Sources: numbered, title, URL, access date.

Keep the report proportional to the request; a brief can be the whole answer. Create a separate artifact only when the user asks or the material clearly needs one.
