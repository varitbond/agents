# Ideas from upstream

This setup started from <https://github.com/bouroo/agents> and no longer merges from it. Upstream is a source of ideas: read what is new, adopt what helps, and record the decision here.

**Last reviewed: v9.6.0-beta.2** (2026-12-16)

## How to review

```bash
git fetch original_origin --tags
git log --oneline v9.6.0-beta.2..original_origin/main
git diff --stat v9.6.0-beta.2 original_origin/main -- AGENTS.md skills
```

Read the changed skills, propose adopt / adapt / skip for each, and wait for the user's choice. Apply by hand, add a row below, then move "Last reviewed". Never merge: the histories are unrelated.

## Where each part came from

| Part | Source |
| --- | --- |
| `swe`, `refactor`, `review`, `verify`, `plan`, `code-modernize`, `skill-creation`, `scripts/install.sh` | v9.5.0, adapted |
| `security-audit`, `system-diagramming`, `solution-architecture`, `plan/references/grilling.md`, `skill-creation/references/harness-design.md`, `confluence`, `commands/cmd-document.md` | v6.8.0, adapted |
| `AGENTS.md` | rewritten from the v9.5.0 structure |
| `drawio-hla-architect`, `review-code-against-confluence`, `confluence/references/write-mechanisms.md`, `scripts/check.py` | original |

## Decisions

| Date | Item | Decision | Reason |
| --- | --- | --- | --- |
| 2026-12-15 | `craft` | replaced by `swe` | newer version of the same skill |
| 2026-12-15 | `verification` | replaced by `verify` | kept its evidence audit and mutation probe |
| 2026-12-15 | `performance` | replaced by `refactor` | kept its tactics as `refactor/references/performance-tactics.md` |
| 2026-12-15 | `modernize-coding` | replaced by `code-modernize` | the new one reads the toolchain instead of fixed version tables |
| 2026-12-15 | `artifacts` | moved into `plan/references/artifacts.md` | only useful while planning |
| 2026-12-15 | `graph-engineering` | kept only its harness design reference | the rest was vocabulary for the old `AGENTS.md` |
| 2026-12-15 | `lifecycle` | dropped | a stage map for the old `AGENTS.md` |
| 2026-12-15 | `cmd-verify`, `cmd-review`, `cmd-refactor` | dropped | same jobs as the new skills |
| 2026-12-15 | hosted third-party Confluence endpoint | dropped | it would receive the user's API token |
| 2026-12-15 | third-party UI and porting tools named in `swe` and `refactor` | dropped | not used here |
| 2026-12-15 | plugin marketplace manifests | dropped | this setup is installed by symlink |
| 2026-12-17 | `AGENTS.md` rules: spec first, empty search, environment first | adopted | cut too far in the rewrite |
| 2026-12-17 | `confluence` from v8.0.0 | adopted, adapted | live pages use `#changeN` and its column sets; round counting and keeping older markers follow the live pages instead |
| 2026-12-17 | `unslop` from v8.0.0 | two rules moved into `swe` | the rest was already there or known to the model |
| 2026-12-17 | `grilling` | moved into `plan/references/grilling.md` | same interview method as `plan` |
| 2026-12-17 | v9.6 report templates and gotchas | adopted | in `plan`, `verify`, `refactor`, `code-modernize`, `skill-creation` |
| 2026-12-17 | v9.6 invocation metadata (lite and full) | declined | agents only need to know the skills exist |
| 2026-12-17 | `problem-details` from v8.0.0 | skipped | RFC 9457 is public knowledge |
| 2026-12-17 | `wayfinder` | dropped | the user rarely has work that spans many days; `plan` covers the rest |
| 2026-12-17 | `teamwork` | dropped | its core rules are in `AGENTS.md` section 5; harness design moved to `skill-creation` |
| 2026-12-17 | `evals` | dropped | there is no suite to run; before-and-after comparison is in `skill-creation` |
| 2026-12-17 | `design-pattern-selection` | dropped | mostly public knowledge |
| 2026-12-17 | `indexed-search` | dropped | `tgrep` is not installed and the repositories are small; the `rg -r` trap is in `AGENTS.md` |
| 2026-12-17 | `domain-modeling` | dropped | no project keeps a `CONTEXT.md`; the format and the decision-record test are in `solution-architecture` |
| 2026-12-17 | `solution-architecture` theory files | shortened | definitions the model knows are gone; trade-offs, measures, skeletons, and pitfalls stay |
| 2026-12-17 | `AGENTS.md` rule: when to split work between agents | adopted | one line; stops small jobs from being split at extra token cost |
| 2026-12-17 | v9.6.0-beta.2 performance ladder and technique catalog | adopted, merged | the ladder is in `refactor/references/performance.md`; techniques joined `performance-tactics.md` instead of a second catalog in `swe` |
| 2026-12-17 | `AGENTS.md` rules: read the live system, label assumptions, update tests and read the diff, what compression keeps, unattended scope | adopted | missed in the rewrite |
| 2026-12-17 | `plan`: rejected options, quoted approval | adopted | from the v8 plan shape and v9.6 |
| 2026-12-17 | `swe` typed mocks; `review` owed lines; Java `--release` trap | adopted | from v8 `quality`, `unslop`, `cmd-review`, and `modernize-coding` |
| 2026-12-17 | v8 harness design | adopted in part | two axes, environment, schema cost, and state check; the graph vocabulary stays out |
| 2026-12-17 | v8 delivery plays, runtime state, and graph references; SOUL file | skipped | organization process and vocabulary this setup does not use |
| 2026-12-17 | upstream's draw.io fork with a QA script | adopted | replaces the older single-file skill; both scripts read in full and tested. Changed: organization names made generic and the two organization logos removed from the palette (the real palette lives in a machine-local `private/` copy), `--strict` now counts warnings as errors as its help says, the demo writes to the current directory and centres its nodes. Kept from ours: the layer taxonomy and the MySQL, MongoDB and Vault styles, now in `references/`; dropped our seeklogo Kong icon, which the QA rejects |
| 2026-12-17 | v8 Go version table | skipped | upstream dropped it in v9; a fixed table goes stale (it stops at Go 1.26), and `code-modernize` checks new code with `go fix -diff` against the declared version |
| 2026-12-17 | v8 `lead` and `worker` agents | skipped | upstream dropped them in v9; their core rules are in `AGENTS.md` section 5, and the files would need an installer column and per-tool formats |
| 2026-12-17 | v8 automation template | skipped | upstream dropped it in v9; the unattended-run rule is in `AGENTS.md` section 6, and nothing runs unattended yet |
| 2026-12-17 | `go-style`, `spring-boot` (not from upstream) | dropped | general knowledge that had fallen behind Go 1.27 and Spring Boot 4; `swe` and `code-modernize` cover the work, and team conventions belong in each project's own `AGENTS.md` |
| 2026-12-17 | `AGENTS.md` rules: run lookups together and stop when more evidence changes nothing, host tools before the shell, hand over the artifact, one piece at a time, end clean, the lead never implements, briefs name the evidence to return, bounded re-split, how to judge a new line | adopted | from v9.6 and the old fork; the rewrite optimized for size, but the user wants balance |
| 2026-12-17 | `design-pattern-selection` | restored, supersedes the drop above | the user wants balance over minimum size; it holds the no-pattern gate and each pattern's pros and cons |
| 2026-12-17 | `ui-sdk` notes in `swe` | adopted from v9.6.0-beta.2, supersedes the third-party UI drop above | the user's choice |
| 2026-12-17 | v9.6 invocation metadata (lite and full) | adopted verbatim in the seven skills that came from upstream, supersedes the decline above | the user's choice: automatic use stays small and safe, and a skill called by name runs in full |
| 2026-12-17 | lite and full tables for `solution-architecture` and `security-audit` (not from upstream) | added | both have a small answer-in-chat path and a large file-writing path; the other five own skills have no such split or already choose their own mode |

The tag `before-trim` holds every skill dropped on 2026-12-17 after that tag, these two included: `git checkout before-trim -- skills/<name>` restores one.

Upstream merged 14 skills into others in v7.0.0, then removed 10 more in v9.0.0 without recording a reason, so a v9 removal is not evidence that a skill is redundant here.
