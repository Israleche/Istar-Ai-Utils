---
name: decision-support
description: Stress-test a decision or plan with multiple models and a relentless interview. Use for architecture choices, framework selection, stress-testing plans or security decisions, multi-model second opinions, or sharpening a loose idea before building. Not for root-causing a reproducible bug (debug-loop), pentesting or auditing code (security), or bootstrapping or migrating a project (project-lifecycle).
---

# Decision support

Two tools for the same goal: expose assumptions before committing to a direction.

## Route by need

| Need | Read |
|---|---|
| Independent opinions from several models, consensus and dissent | `references/council/SKILL.md` |
| Relentless interview to sharpen a plan or design | `references/grill-me/SKILL.md` |

## Workflow

1. **Frame the decision**: one specific choice, who decides, by when, and the constraints (budget, compatibility, deadline, legal). "Which X" beats "thoughts on X".
2. **Classify reversibility**: one-way door (contracts, data migrations, public commitments, schema changes) vs two-way door (config, copy, flags). Two-way: decide fast on ~70% of the information. One-way: slow down and premortem.
3. **Take the outside view first**: name the reference class of similar decisions and its base rate before forecasting from this plan's details. Deviate only with stated reasons.
4. **List the real options**, including "do nothing" when viable and what staying costs.
5. **Separate evidence from assumption**: tag each claim measured / estimated / assumed / opinion, and mark the load-bearing assumptions the decision collapses without.
6. **Collect independent inputs before sharing them** (council), then compare on explicit criteria.
7. **Steelman, then red-team**: the strongest honest case for the leading option, then the strongest case against it. A plan that only survived a strawman has not been tested.
8. **Premortem**: assume it was chosen and failed 6-12 months out; write why. Turn each cause into a mitigation or a watch item.
9. **Recommend one option** with its tradeoffs, the strongest objection and the answer to it, and the trigger that would reverse it.
10. **Record the decision** (context, options, outcome, consequences, confirmation) when it must outlive the session; council's `--output` flag exports ADR-shaped markdown.

## Decision matrix

When comparing several options on several criteria:

- **Gates before scores**: a non-negotiable requirement (compliance, safety, hard budget) rejects an option regardless of its weighted total.
- **Anchored scales first**: define what 1, 3 and 5 mean, with the high end always meaning more desirable ("low cost", not "cost").
- **Weight by swing**: how much the criterion moves from worst to best, not how important it sounds.
- **Sensitivity**: perturb weights and disputed scores. If the ranking flips easily, report the decision as preference-sensitive instead of forcing a winner.
- **Do not average disagreement**: different evidence, different reading of a scale, or different values? Resolve the first two; show the third as separate scenarios.

## Output format

Every recommendation ends like this:

```
Recommendation: <one option, one sentence>
Why: <2-4 load-bearing reasons>
Tradeoffs: <what you give up; strongest counterargument>
Confidence: <high | medium | low> because <evidence state>
Reverse if: <observable trigger that would change the answer>
Cheapest next step: <smallest reversible test first>
```

## Rules

- A council is not a vote; it is a search for blind spots. Keep dissent visible; when all models agree, name the assumption the agreement rests on.
- Do not ask a model about its own provider's pricing or limits from memory.
- Reversible choices: decide quickly. Irreversible: spend the time.
- A recommendation without a reversal trigger is a prediction, not a decision.
- Stop when additional opinions no longer change the recommendation.

## References

- `references/council/` — multi-model consultation and synthesis.
- `references/grill-me/` — interview protocol for plans and designs.
