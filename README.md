# agents

One shared setup for every coding agent on this machine: Claude Code, Codex, GitHub Copilot, Gemini, opencode, Kilo, DeepSeek Harness, and others. A single entry point ([`AGENTS.md`](AGENTS.md)) carries the working rules and four decision-point gates; fourteen skills load on demand.

It started as a fork of [bouroo/agents](https://github.com/bouroo/agents) and now has its own history. Upstream is read for ideas, never merged; every adopt-or-skip decision is recorded in [`UPSTREAM.md`](UPSTREAM.md).

## How it works

- **One source of truth.** `AGENTS.md` holds the rules: request classification, the work loop, code, safety, multi-agent work, sessions, and which skill fits which situation. The installer links it into each tool under the name that tool expects (`CLAUDE.md`, `GEMINI.md`, `copilot-instructions.md`, ...).
- **Four forced lines at decision points.** `ASK:` before the first edit, `INTENT:` before a behavior-changing edit, `AUTH:` before any outward or irreversible step, `OWED:` closing every report.
- **Skills load on demand.** Only names and descriptions sit in the always-loaded context; a skill body loads when its trigger holds. `swe` applies automatically and silently; most others run in lite scope on their trigger and ask for their options when invoked by name.
- **Language.** Replies follow the user's language (Thai in, Thai out; English in, English out). Code, comments, and commit messages are English only. New Confluence pages default to English.
- **Scope precedence.** A project's own instruction file wins over this one where they conflict.

## Methodology

Every request runs the same loop, with the four gates forced at their decision points:

```mermaid
flowchart TD
    REQ["Request"] --> ASK["ASK: goal / context / constraints / done-when"]
    ASK --> CLS{"§1 Classify"}
    CLS -->|question| ANS["Find the answer; change nothing"]
    CLS -->|trivial| TRV["Do it + the obvious check"]
    CLS -->|"ambiguous / irreversible / plan asked"| PLN["plan: interview, plan artifact, stop for approval"]
    CLS -->|task| DEF["§2 Name the check that proves it done"]
    PLN -->|approved| DEF
    DEF --> EVD["Read the real source; label assumptions"]
    EVD --> REC["Commit to one approach"]
    REC --> INT["INTENT: code does X / check expects Y / spec says Z"]
    INT --> EDT["Smallest correct change (swe applies)"]
    EDT --> AUT{"Outward / irreversible step?"}
    AUT -->|yes| ATH["AUTH: quote the user's words, else stop and ask"]
    AUT -->|no| VER["verify: run checks, read outputs"]
    ATH --> VER
    VER -->|"fail, at most 3 attempts"| EDT
    VER -->|pass| REV["review: diff vs spec, one verdict"]
    REV --> OWD["OWED: outcome first, caveats, skipped steps named"]
    ANS --> OWD
    TRV --> OWD
```

The other skills load on their own triggers: restructuring without changing behavior (`refactor`), bringing code to current idioms (`code-modernize`), choosing a design pattern, security review, Confluence work, solution design, diagrams, and changing this setup itself.

## Architecture

The repository is the source of truth; the installer links it into each tool, so a `git pull` here updates every tool at once:

```mermaid
flowchart LR
    subgraph repo["this repo"]
        AG["AGENTS.md<br/>rules + four gates"]
        SK["skills/<br/>14 on-demand skills"]
        CM["commands/<br/>slash commands"]
    end
    INST["scripts/install.sh<br/>HOSTS table"]
    AG -->|"symlink, renamed per tool"| INST
    SK -->|"whole-directory symlink"| INST
    CM -->|symlink| INST
    INST --> H1["claude · ~/.claude"]
    INST --> H2["codex · ~/.codex"]
    INST --> H3["copilot · ~/.copilot"]
    INST --> H4["gemini · opencode · kilo · dsh · ..."]
    H1 & H2 & H3 & H4 -->|trigger holds| LOAD["skill body loads"]
```

## Repository layout

```
AGENTS.md                  # the entry point, loaded by every session
UPSTREAM.md                # ideas read from upstream and the decision on each
skills/                    # one directory per skill: SKILL.md + references/
commands/                  # slash commands (cmd-document)
scripts/install.sh         # host-aware installer (the only host-specific code)
scripts/check.py           # repository checks
LICENSE.md, NOTICE         # Apache-2.0 and attribution
```

## Skills

| Skill | Use when |
| --- | --- |
| `plan` | Scope is ambiguous, a step is irreversible or outward-facing, a plan was requested, or the user asks to be grilled. Interviews, writes the plan, stops for approval. |
| `swe` | Writing, reviewing, or refactoring code in any language: clarity, naming, errors, trust boundaries, security, resources, concurrency, tests, idiom currency, unslopping AI output, and UI behavior (ui-sdk). |
| `design-pattern-selection` | Choosing a design pattern for an implementation task, or concluding none is needed, with tradeoffs and a minimal skeleton. |
| `refactor` | Restructuring correct-but-unclear, unsafe, or slow code without changing behavior: finding a bottleneck, speeding up a measured hot path behind a frozen interface, or moving code to the layer it belongs in. |
| `code-modernize` | Bringing code to the language's current idioms through the ecosystem's own fixers (`go fix`, ruff, clippy, OpenRewrite, ...). Reads the target version from the project. |
| `review` | A diff is written and someone must decide whether it merges. Read-only, by severity, one verdict. |
| `verify` | Before claiming work done, or judging any completion claim: run the checks and read the output. |
| `security-audit` | Vulnerability review of a codebase, API, service, CLI, or library, with calibrated severity and demonstrated impact. |
| `review-code-against-confluence` | Checking that code matches its Confluence spec before a push or MR, as a read-only alignment report. |
| `confluence` | Any Confluence read or write through the Rovo or mcp-atlassian MCP servers, with a REST fallback when MCP writes are blocked. |
| `solution-architecture` | Designing a system: requirements, quality scenarios, option tradeoffs, ADRs, C4 views, estimates, and the project glossary. |
| `drawio-hla-architect` | High-level architecture diagrams as `.drawio` files: seven swimlanes, a lifecycle colour matrix, a standard palette page, and a strict QA script. |
| `system-diagramming` | A system map as one interactive HTML page from a typed JSON model. |
| `skill-creation` | Creating or revising a skill, or designing an agent, workflow, or tool surface. |

Invocation is declared per skill in `metadata.invocation` and `metadata.auto_scope`:

| Mode | Behavior | Skills |
| --- | --- | --- |
| `auto` + `full` | Applies on its trigger, silently. | `swe` |
| `dual` + `lite` | On its trigger it runs in lite scope: the smallest safe subset, no questions. Invoked by name it confirms its options and runs at full scope. | `plan`, `refactor`, `code-modernize`, `review`, `verify`, `security-audit`, `solution-architecture`, `skill-creation` |
| none | Applies on its trigger as written. | the rest |

Lite scope means no behavior-changing action, no scope wider than the trigger, and no check that changes the repository or reaches outside it.

## Install

```sh
git clone https://github.com/varitbond/agents.git ~/Documents/agents
cd ~/Documents/agents
./scripts/install.sh detect     # show the tools found on this machine
./scripts/install.sh install    # install into every detected tool
./scripts/install.sh status     # check what is linked where
```

The installer links `AGENTS.md` (renamed per tool), `skills/`, and `commands/` into each tool's config directory. If a tool's `skills/` already holds its own entries (Codex and Claude do), it links each skill one by one instead, so nothing is hidden; new skills then need an install re-run. Real files are never overwritten.

| Command | Effect |
| --- | --- |
| `detect` | List detected tools |
| `list` | List every supported tool |
| `install [<code>...]` | Install (default: all detected tools) |
| `uninstall [<code>...]` | Remove the links this repo created (real files need `--force`) |
| `status` | State of every artifact on every tool |

Options: `--all` (include undetected tools), `--copy` (copy instead of link), `--force` (replace foreign links, refresh copies), `--dry-run`.

Supported tools: `gemini`, `codex`, `claude`, `copilot`, `dsh`, `qwen`, `opencode`, `kilo`, `openclaw`, `hermes`, `pi`, `omp`, `minimax` (Antigravity shares the Gemini directory). Adding one is one line in the script's `HOSTS` table.

### Machine-local files

Git ignores these; they never leave the machine through this repository.

| Path | Purpose |
| --- | --- |
| `skills/confluence/config.env` | Personal API token for Confluence REST writes, as described in [write-mechanisms](skills/confluence/references/write-mechanisms.md). |
| `skills/drawio-hla-architect/private/` | Optional draw.io palette with organization names and logos, kept in a separate private repository. The generator uses it when present and falls back to the generic palette in `resources/`. |

## Check

```sh
python3 scripts/check.py
```

It checks skill frontmatter and description length, that every skill is routed from `AGENTS.md`, links, the size of `AGENTS.md` (10,000 bytes, since it loads into every session), that credential files are ignored, and that no secret or internal identifier is present.

## Working on this repository

`main` is the only long-lived branch. Because `~/Documents/agents` is the live setup every tool reads, make changes in a separate worktree so half-done work never reaches a running agent:

```sh
git worktree add ../agents-wip -b feat/<name> main
# edit in ../agents-wip, then: python3 scripts/check.py
git merge feat/<name>              # from ~/Documents/agents
git push origin main
git worktree remove ../agents-wip
```

To take ideas from upstream, fetch it (`git fetch original_origin --tags`; push to it is disabled), read what changed with the commands in [`UPSTREAM.md`](UPSTREAM.md), bring in what helps on a branch as above, and record the decision there.

### Add a skill

A skill's text is instruction every agent will follow, so a skill from a zip or another repository is untrusted until it has been read in full.

1. Extract it into an empty directory outside this repository. Run nothing from it.
2. Read every file. Look for steps that send data out, delete files, or use tokens; for client names, internal links, or secrets; and for overlap with an existing skill.
3. In a worktree as above, place it at `skills/<name>/`, where the directory matches `name` in `SKILL.md`. Add `metadata.invocation` and `metadata.auto_scope` like the other skills.
4. Add a row to the Skills table above, and route it from the table in `AGENTS.md` section 7: `check.py` fails on an unrouted skill.
5. Run `python3 scripts/check.py`, merge, then `scripts/install.sh install claude codex` so the tools that link per skill see it.

To ask an agent to do this, say: "Add the skill in `<path>.zip` following README > Add a skill; stop for my approval after step 2; do not push."

To try a skill before adopting it, extract it to `~/.claude/skills/synced/<name>/` instead: Claude sees it on this machine only, and it never reaches git.

## License

[Apache-2.0](LICENSE.md). Derived from [bouroo/agents](https://github.com/bouroo/agents); see [NOTICE](NOTICE).
