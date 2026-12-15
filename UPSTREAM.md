# Ideas from upstream

This setup started from <https://github.com/bouroo/agents> and no longer merges from it. Upstream is a source of ideas: read what is new, adopt what helps, and record the decision here.

**Last reviewed: v9.5.0** (tag of 2026-12-08)

## How to review

```bash
git fetch original_origin --tags
git log --oneline v9.5.0..original_origin/main
git diff --stat v9.5.0 original_origin/main -- AGENTS.md skills
```

Read the changed skills, propose adopt / adapt / skip for each, and wait for the user's choice. Apply by hand, add a row below, then move "Last reviewed". Never merge: the histories are unrelated.

## Where each part came from

| Part | Source |
| --- | --- |
| `swe`, `refactor`, `review`, `verify`, `plan`, `code-modernize`, `skill-creation`, `scripts/install.sh` | v9.5.0, adapted |
| `security-audit`, `system-diagramming`, `solution-architecture`, `design-pattern-selection`, `domain-modeling`, `grilling`, `wayfinder`, `indexed-search`, `teamwork`, `evals`, `confluence`, `commands/cmd-document.md` | v6.8.0, adapted |
| `AGENTS.md` | rewritten from the v9.5.0 structure |
| `drawio-hla-architect`, `go-style`, `spring-boot`, `review-code-against-confluence`, `confluence/references/write-mechanisms.md`, `scripts/check.py` | original |

## Decisions

| Date | Item | Decision | Reason |
| --- | --- | --- | --- |
| 2026-12-15 | `craft` | replaced by `swe` | newer version of the same skill |
| 2026-12-15 | `verification` | replaced by `verify` | kept its evidence audit and mutation probe |
| 2026-12-15 | `performance` | replaced by `refactor` | kept its tactics as `refactor/references/performance-tactics.md` |
| 2026-12-15 | `modernize-coding` | replaced by `code-modernize` | the new one reads the toolchain instead of fixed version tables |
| 2026-12-15 | `artifacts` | moved into `plan/references/artifacts.md` | only useful while planning |
| 2026-12-15 | `graph-engineering` | kept only `teamwork/references/harness-design.md` | the rest was vocabulary for the old `AGENTS.md` |
| 2026-12-15 | `lifecycle` | dropped | a stage map for the old `AGENTS.md` |
| 2026-12-15 | `cmd-verify`, `cmd-review`, `cmd-refactor` | dropped | same jobs as the new skills |
| 2026-12-15 | hosted third-party Confluence endpoint | dropped | it would receive the user's API token |
| 2026-12-15 | third-party UI and porting tools named in `swe` and `refactor` | dropped | not used here |
| 2026-12-15 | plugin marketplace manifests | dropped | this setup is installed by symlink |
