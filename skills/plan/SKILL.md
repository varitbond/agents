---
name: plan
description: Use when a task needs a plan before any change — scope is ambiguous, actions are irreversible or outward-facing, the user asked for a plan, or the user asks to be grilled or to stress-test an idea. Interviews the user, writes the plan artifact, and holds the stop-for-approval gate.
metadata:
  invocation: dual
  auto_scope: lite
---

# Plan First

Use this before any change when scope is ambiguous, an action is irreversible or outward-facing, or a plan was requested. The output is one plan artifact and a stop for approval, never code yet.

## Invocation — lite on trigger, full on request

**Two paths.** On its own trigger this skill runs in lite scope: the smallest safe subset of its work — no behavior-changing action, no scope wider than the trigger implies, no check that mutates the repo or reaches outside it, no options question. Invoked by name it runs at full scope, after confirming its options.

| Option | Values | Lite (auto) | Full (manual) |
| --- | --- | --- | --- |
| Scope | what the plan must cover — goal, files, systems | the ask as stated | the ask plus what only the user can settle |
| Depth | design only · design plus ordered steps and a check per step | design plus ordered steps | design plus ordered steps and a check per item |
| Plan artifact | in the chat · a file in the repo (path) | in the chat | a file in the repo when the repo keeps plans |

- Auto path — the skill fires on its trigger: run the lite column, silently. Never ask, never widen scope, never take a full-scope value.
- Manual path — the user invoked this skill by name: ask once before doing anything, one message listing each option's values with the full-scope value marked recommended. Skip any option the request or the repo already answers.
- After the answer, restate the chosen options in one line and run the full path.

## 1. Interview first

- Ask every question whose prerequisites are settled in one numbered round, each carrying your recommended answer, until you could write the spec without guessing; for a large decision tree, or when the user asks to be grilled, read [grilling](references/grilling.md).
- Prefer a choice between concrete options over an open question, because a menu is easier to answer than a blank page.
- Skip questions the repo already answers: read the code, the manifests, and the history first.
- Stop interviewing when more answers cannot change the plan.

## 2. Write the plan artifact

Read [references/artifacts.md](references/artifacts.md) when the work spans sessions or the user wants files: it fixes the `intent.md`, `spec.md`, `PLAN.md`, and `STATUS.md` shapes. Otherwise cover these in the reply:

- Goal, with completion criteria.
- Context: the files and systems the work touches.
- Approach: the design before the code — the entities touched, where the change fits, and the ordered steps — so generation translates an agreed shape, not a guess.
- Constraints: what must not change, plus the limits on scope and environment.
- Done-when: each item named with the check that confirms it.
- A performance goal names the metric, the workload, and the number: "p99 latency at 500 rps" can be checked, "make it faster" cannot.
- Exactly one recommendation, not a menu of approaches, plus the options considered and why each lost.
- For parallel work, the units, each unit's owned files, and each unit's done check.

```markdown
# [Goal]

## Context
[files, systems, and the code the change touches]

## Approach
[the shape before the code: entities, where the change fits, ordered steps]

## Rejected options
| Option | Gains | Why not |
| --- | --- | --- |

## Constraints
[what must not change; scope and environment limits]

## Done when
| Item | Check | Pass signal |
| --- | --- | --- |
| [item] | [command or observation] | [what proves it passed] |

## Parallel units (only when work fans out)
| Unit | Owned files | Done check |
| --- | --- | --- |

## Authorization needed
- [ ] [outward or irreversible step] -> [the user's words that approve it]
```

## 3. Validate the plan

- Every done-when item names a check that can come back pass or fail; an item no check can confirm goes back to the user as a question.
- Every irreversible or outward step is marked for explicit authorization before it runs.
- A step whose source cannot be located is either researched or asked about, never inferred.
- Parallel or automated work needs a proven inner loop first: one edit-and-check cycle green on a representative change, because scaling a faulty loop multiplies repair cost.

## 4. Stop for approval

- Approval is the user's words; a clean tree or a green build authorizes nothing.
- After approval, implement in a fresh context from the plan, not from the conversation that wrote it.

## 5. After implementation

- Review the diff against this plan: every requirement implemented, every listed edge case checked.
- Report only gaps that affect correctness; a plan review is not a style hunt.
- The plan is a maintained record, not a throwaway: a behavior correction updates the plan before the code, a refactor syncs the plan after, and the next iteration starts from it.

## 6. Gotchas

- A plan that only restates the ask adds nothing; it must resolve what the ask left implicit.
- A done-when item with no check cannot be verified and does not belong in the plan.
- Asking questions the repo already answers wastes the scarcest input to the loop.
