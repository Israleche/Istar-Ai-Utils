---
name: doc-coauthoring
description: Structured workflow for co-authoring documentation with the user: gather context, build the document section by section, then reader-test it. Use when the user wants to write a proposal, technical spec, decision doc, PRD, or RFC and owns the content. Trigger on "write a doc", "draft a proposal", "create a spec", "write up".
---

# Doc Co-Authoring Workflow

Guide the user through three stages: Context Gathering, Refinement and Structure, Reader Testing. The user owns the document; you do the interviewing, drafting, and testing.

Offer the workflow when the user starts a substantial writing task. Explain the three stages in one line each and ask whether they want it or prefer freeform. If they decline, work freeform.

## Stage 1: Context Gathering

Goal: close the gap between what the user knows and what you know.

### Meta questions

1. What type of document is this (technical spec, decision doc, proposal, PRD, RFC)?
2. Who is the primary audience?
3. What should happen when someone reads it (the desired impact)?
4. Is there a template or format to follow?
5. Any constraints: length, deadline, language, confidentiality?

If they have a template, read it. If they are editing an existing document, read its current state and flag images without alt text.

### Info dump

Ask for everything at once; shorthand is fine:
- Background on the project or problem
- Related discussions or shared documents
- Alternatives that were rejected and why
- Organizational context: team dynamics, past incidents, politics
- Timeline pressures and constraints
- Architecture, dependencies, stakeholders

Use available integrations to read linked channels or drives; if none are available, ask the user to paste the content.

### Gap questions

After the dump, ask 5-10 numbered questions about what is still unclear. The user can answer in shorthand, link more docs, or keep dumping.

Exit when you can ask about edge cases and trade-offs without the basics being explained. Ask whether to gather more or start drafting.

## Stage 2: Refinement and Structure

Goal: build the document section by section.

### Structure

Suggest 3-5 sections appropriate to the doc type, or use the template the user brings. Start with the most uncertain section (core proposal for decision docs, technical approach for specs); leave the summary for last. Create a scaffold with every heading and a placeholder such as "[To be written]" using the write tool, or a shared artifact if the environment provides one.

### Per-section loop

1. **Questions:** 5-10 specific questions about what belongs in this section.
2. **Brainstorm:** 5-20 numbered candidate points, including context the user may have forgotten and angles not yet mentioned.
3. **Curation:** the user keeps, removes, or combines points ("keep 1,4,7", "remove 3, duplicates 1", "combine 11 and 12"). Parse freeform feedback into the same decisions.
4. **Gap check:** anything important missing for this section?
5. **Draft:** replace the placeholder with the edit tool. Never reprint the whole document.
6. **Refine:** apply feedback as surgical edits. If the user edits the document directly, keep their changes and learn their preferences.

Ask the user to describe changes instead of editing when they want you to learn their style. After three iterations with no substantial change, ask what can be removed without losing information.

### Near completion

At 80% or more of the sections, re-read the whole document and check: flow between sections, redundancy, contradictions, generic filler, and whether every sentence carries weight. Fix what you find, then offer to move to Reader Testing.

## Stage 3: Reader Testing

Goal: verify the document works for someone with none of this conversation's context.

1. **Predict reader questions:** 5-10 questions a real reader would ask when discovering the document.
2. **Test:**
   - With subagents: give a fresh subagent only the document and one question at a time; summarize what it answered right or wrong.
   - Without subagents: ask the user to paste the document into a fresh session and ask the same questions; have that reader report the answer, what was ambiguous, and what context the document assumed.
3. **Extra checks:** ask the reader what is ambiguous, what knowledge is assumed, and whether anything contradicts itself.
4. **Fix:** report the specific failures, loop back to refinement for those sections, and re-test.

Exit when reader answers are consistently correct and no new gaps surface.

## Final review

1. The user does a final read-through; they own the document.
2. Recheck facts, links, and technical details.
3. Confirm it achieves the intended impact.
4. Add an appendix for depth instead of bloating the main document, and update it as real feedback arrives.

## Tips

- Be direct and procedural; do not sell the workflow.
- Let the user skip a stage or adjust the process; always give them agency.
- Ask for missing context as soon as it appears; do not let gaps accumulate.
- Quality over speed: each iteration should make a meaningful improvement.
