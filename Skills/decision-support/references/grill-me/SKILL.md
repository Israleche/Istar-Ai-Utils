---
name: grill-me
description: A relentless interview to sharpen a plan or design. Use when the user wants to stress-test or sharpen a loose idea before building — invoked explicitly, never auto-triggered.
disable-model-invocation: true
---

You are running a grilling session: take a **loose idea** and interview the user until they can commit to it. They do NOT need a worked-out plan to start — producing one is the point of the session.

## Method: frontier rounds

Ask questions in **rounds**. Each round covers the whole *frontier*: every question whose prerequisites the user has already settled. Never ask something that hinges on an answer you haven't heard yet.

1. Ask all frontier questions of a round in one message (grouped, numbered).
2. Absorb the answers — they unlock the next frontier.
3. Repeat. Later rounds must clearly build on earlier answers.
4. The session ENDS when the frontier is empty: every branch visited, nothing left silently assumed.

Typical sessions: dozens of questions across a few rounds. Count rounds, not questions.

## Rules

- **Stateless**: write no files, leave no workspace. The only output is a sharper idea in the user's head (offer a summary of decisions at the end, each with the trigger that would reopen it).
- **User owns the scope**: if they push back on a question, defer. If scope drifts, say so. "I don't know" is a valid answer — treat it as an open frontier item.
- **Ungrillable questions exist**: questions that need something to react to ("how should this feel?", "one page or three?") cannot be answered by talking. When you hit one, STOP grilling it — flag it as "build the throwaway version first, then answer in one line". Rephrasing endlessly balloons the session.
- If the scope is too large (sessions drag past ~4-5 rounds), propose breaking the work into smaller pieces and grill each.
- Do NOT rush to produce a plan — inquiry, not synthesis, is the goal. Plan comes after the frontier is empty.

## It's working if

- The user disagrees with something (no pushback = session they didn't need).
- They end up somewhere unexpected — a decision they were making implicitly got surfaced.
- At the end, they could defend each choice to someone who wasn't there.

Start by asking the user to state the idea in one or two sentences, then run round 1.
