---
name: evals
description: "The harness regression suite: a set of realistic tasks, each a prompt plus objective checks, run on a schedule and whenever `AGENTS.md`, a skill, a hook, or the model changes, blocking a merge that lowers the pass rate. Use when changing the doctrine itself, converting an incident into a permanent regression, judging whether a change to the setup helped, or setting up a suite for a repo whose instruction files agents execute."
---

# Evals

This setup is **configuration an agent executes** — `AGENTS.md`, skills, commands, hooks, gates — which is the definition of code: versioned, reviewed, **regression-tested**. An eval is one realistic task plus objective checks; the suite is the set. Its pass rate over time is the only honest answer to "did that change make the agent better or worse?" — an instruction edit that reads well and degrades behavior is indistinguishable from a good one until it is run.

> **Override.** A project-level eval suite that explicitly supersedes this skill wins.

## An eval is a prompt plus objective checks

Two parts, the second making it an eval rather than an example:

- **The task** — a realistic request of the kind the agent actually receives, specific enough to have a right answer. "Refactor the config loader" is not an eval; "the loader duplicates env parsing in three places; consolidate it and keep the CLI flags identical" is.
- **The checks** — executable conditions run against the agent's output, yielding pass or fail without a human reading the transcript: a named command and its expected observable — exit 0, a query count, a response body, a file that exists with a given shape.

A check a human must judge is not objective, and an eval made of them drifts with whoever reads it. Keep checks mechanical ([verify](../verify/SKILL.md) owns the evidence standard they invoke).

## Size it to the harness, not to completeness

A suite is not a coverage exercise. Twenty to fifty realistic tasks spanning the behaviors the setup governs — intake routing, gate emission, verification discipline, context handling — catch a regression and stay small enough to run often; three hundred nobody runs has a pass rate of zero in practice. Start with failures already seen; grow on incident, not ambition.

**Prefer tasks drawn from real runs.** A task extracted from an actual episode — a gate that went unemitted, a check narrated instead of run — is a regression test with a proven failure mode. Invented tasks test what you imagined; extracted ones test what happened.

## When it runs

- **On schedule** — a standing cadence, so drift from a model change is caught without anyone remembering to look.
- **On any change to the harness** — `AGENTS.md`, any `SKILL.md`, a command, a hook, a gate, or the pinned model. This is the load-bearing trigger: an instruction edit's whole claim is that it improves behavior, and the suite is where that claim is tested instead of asserted.
- **On incident** — every production incident caused by agent behavior becomes a permanent eval *after the fix ships*, so the class cannot return silently.

## What a regression means

A change that lowers the pass rate **blocks the merge** until fixed or the eval is deliberately retired with a reason. Two honest outcomes and one dishonest one:

- **Fix the change** — the regression is real and the edit was wrong.
- **Retire the eval, with a reason** — the behavior it asserted was itself wrong and the setup deliberately moved. Retiring is legitimate; retiring *because it failed* is the setup grading its own homework.
- **The dishonest one** — loosen the check until it passes: a metric edited by the party it measures. The eval's target is set by the harness's intent, not by what the change made easy to assert.

Never let the agent that wrote the change write the check that judges it — the independence rule for any verifier.

## Running unattended

A suite earns its keep when no human reads the transcript — CI, a scheduled run, parallel invocations. Three conditions make that safe, all ordinary rules with nobody watching:

- **The check gates the stop.** Unattended, "looks done" has no corrector, so the run ends because the check passes, not because the agent decided it was finished. A check the agent only remembers to run fails open as attention drifts; wire it as a gate.
- **The tool surface is pre-scoped.** An unattended run is granted a narrow, declared tool set before it starts, not asked to stay in bounds — less confusion, misuse, and injection exposure ([harness-design](../teamwork/references/harness-design.md)).
- **Authority still terminates in a human.** No autonomy authorizes an outward or destructive step. A scheduled run ends local and emits `OWED:`, exactly as an interactive one does — the `AUTH:` gate does not relax because nobody is present to be asked.

Unattended operation is a *degree of attention*, never a degree of authority.

## Changing the setup itself

A new gate or sharpened rule is a hypothesis that the agent will fail less often. Run the suite before and after: keep a change that holds the pass rate, revert one that lowers it. On a model upgrade, run it *with a control removed* before assuming the control is still needed — a rule the suite passes without is dead weight.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| Checks a human must judge | Make them mechanical: a command plus its expected observable |
| A suite too large to actually run | 20-50 realistic tasks; grow on incident, not ambition |
| Invented tasks only | Extract from real runs; a proven failure mode beats an imagined one |
| Running only on a schedule | Trigger on harness change too — that is the load-bearing case |
| Loosening a check so a change passes | Block the merge; the change is wrong or the eval is deliberately retired |
| The change author writing its checks | Same independence rule as any verifier — separate the actors |
| An incident fixed and forgotten | Convert it to a permanent eval after the fix ships |
| Assuming a control is still needed | Run the suite with it removed on each model upgrade |

Distilled from Anthropic's *AI-native SDLC playbook*: continuous evals as the AI-native equivalent of a QA stage gate — a maintained task set with objective checks, re-run on schedule and on any change to the agent's configuration, blocking merges that lower the pass rate, with every incident becoming a permanent regression.
