---
name: skill-creation
description: Use when creating a new skill or revising an existing one — when a repeated workflow is about to be captured, after real runs expose what a skill missed, or when designing an agent, a workflow, or a tool surface.
metadata:
  invocation: dual
  auto_scope: lite
---

# Author a Skill

A skill captures a repeated workflow so its procedure loads only when the trigger holds. Author it from real expertise and refine it with real runs, not from general model knowledge.

When designing an agent, a workflow, or a tool surface rather than a skill, read [harness-design](references/harness-design.md).

## Invocation — lite on trigger, full on request

**Two paths.** On its own trigger this skill runs in lite scope: the smallest safe subset of its work — no behavior-changing action, no scope wider than the trigger implies, no check that mutates the repo or reaches outside it, no options question. Invoked by name it runs at full scope, after confirming its options.

| Option | Values | Lite (auto) | Full (manual) |
| --- | --- | --- | --- |
| Action | create a new skill · revise an existing one | revise when a target is named, otherwise create | create or revise, as the request says |
| Target | the skill name or path | the skill the request names | the skill the request names |
| Invocation | auto — applies on its trigger at full scope · dual — lite on trigger, full when invoked by name | auto | dual |

- Auto path — the skill fires on its trigger: run the lite column, silently. Never ask, never widen scope, never take a full-scope value.
- Manual path — the user invoked this skill by name: ask once before doing anything, one message listing each option's values with the full-scope value marked recommended. Skip any option the request or the repo already answers.
- After the answer, restate the chosen options in one line and run the full path.

## 1. Start from real expertise

- Extract from a hands-on task: the steps that worked, the corrections made, the input and output formats, and the context provided.
- Or synthesize from project artifacts: runbooks, review comments, and version history.
- Route a correction before capturing it: an API change that makes the mistake unexpressible, then a lint/type/test check, then a skill line — prose is the smallest, least reproducible layer, for judgment only.

## 2. Frontmatter contract

- `name` is lowercase with hyphens and short; `description` states what the skill does and when to use it, with trigger phrases a user would actually say.
- `metadata.invocation` and `metadata.auto_scope` declare how the skill runs: `auto`/`full` applies silently on its trigger; `dual`/`lite` applies lite on its trigger and full when invoked by name.

```markdown
---
name: <lowercase-hyphen-name>
description: <when to use it, in the user's own phrases, then what it does. Not for X (other skill).>
metadata:
  invocation: auto | dual
  auto_scope: full | lite
---
```

## 3. Body budget

- Keep core instructions in the body, under 500 lines; move detail to `references/` files, each with an explicit load condition ("read X when Y"), never a bare "see references/".

## 4. Write for the agent

- Per line, ask: would the agent get this wrong without it? If no, cut it.

## 5. One coherent unit

- Too narrow forces several skills to load, with overhead and conflicting instructions; too broad will not trigger precisely.

## 6. Calibrate prescriptiveness

- Give freedom where variation is fine and explain why; give exact steps where fragility matters; prefer defaults over menus, and procedures over declarations.

## 7. Include what the agent lacks

- Gotchas for environment facts that defy reasonable assumptions, with corrections recorded here.
- Output templates for concrete structures, and checklists for ordered multi-step work.

## 8. Refine with real execution

- Run the skill on real tasks, read execution traces not just outputs, and feed all results back; a rule that never fires gets cut.
- To judge a change, run the same two or three real tasks with the old and the new version and compare the results; keep the change only when it does not do worse.

## 9. In this setup

- Skills live at `skills/<name>/SKILL.md`; keep the set small, because a repeated workflow earns a skill and a one-off stays a prompt.
- Read a third-party skill in full before adding it: its text is instruction the agent will follow.

## 10. Done when

- [ ] `name` matches its directory; `description` says what and when, in words a user would say, within 1024 characters
- [ ] `metadata.invocation` and `metadata.auto_scope` set: `auto`/`full` for silent craft, `dual`/`lite` for a skill with options
- [ ] No trigger overlaps another skill: two skills on one trigger both load, and their instructions fight
- [ ] The description names the user's intent, not only a tool, and does not match every prompt
- [ ] Every line survives "would the agent get this wrong without it?"
- [ ] Body under 500 lines; detail is in `references/` with a load condition
- [ ] A template exists for each structured artifact it produces
- [ ] `AGENTS.md` section 7 routes to it, and `python3 scripts/check.py` passes
