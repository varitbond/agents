# Standard Spec-Code Alignment Report

Use only in standard mode. The report must read as a human technical review, not an agent transcript or generated checklist. Translate headings naturally for Thai reports. Keep one source of truth per fact and delete unused optional sections.

```markdown
---
schema_version: "1.3"
report_status: "awaiting-decision"
report_mode: "standard"
report_language: "<th|en>"
report_id: "<stable generated ID>"
created_at: "<ISO-8601 with timezone>"
updated_at: "<ISO-8601 with timezone>"
scope: "<whole-repository / unpushed-commits / uncommitted / combined / mr>"
source_ref: "<ref or worktree>"
source_sha: "<sha or null>"
target_ref: "<ref or null>"
target_sha: "<sha or null>"
merge_base: "<sha or null>"
mr_url: "<URL or null>"
---

# Code–Spec Review: <service / MR>

## Bottom line

In two or three short paragraphs, state what changed, whether code and specs agree, the real consequence, and the exact decision requested now. Name the highest-risk finding IDs and coverage gaps. Do not narrate tools or the review process.

## What changed and what it affects

Explain the change as a concrete flow. Use a table only when several artifacts need exact mapping.

| Artifact or contract | Role and impact | Evidence |
|---|---|---|

<!-- Whole-repository scans only. -->
### Coverage ledger

| Package or contract batch | Status | Contracts | Specs | Gaps |
|---|---|---:|---:|---|

<!-- Only for ordering, state, or side-effect changes. -->
### Runtime flow

`input/payload -> calls/transforms -> state/effects -> output/notification -> ownership`

## Specs checked

| Role | Page / ID / version | Relevant section | Coverage |
|---|---|---|---|

Mention access method/retrieval time once. List an ambiguous or rejected page only when it could plausibly change the conclusion.

## Contract comparison

| Contract fact | Code evidence | Spec evidence | Result / confidence | Finding |
|---|---|---|---|---|

## Findings

### SC-001 — [P1] <plain-language title>

**What differs.** <One factual explanation.>

**Why it matters.** <Trigger, consequence, and affected dependency chain.>

**Evidence.** <Exact code location @ SHA; page ID vN section; relevant test/runtime evidence.>

**Likely direction.** `<code-ahead|spec-ahead|mutual-conflict|not-covered|ambiguous|unavailable>` with `<confidence>` because <reason>. Direction is not authority.

**Options.** Code: <...>. Primary spec: <...>. Dependencies: <...>. Focused verification: <...>.

## Verification and open gaps

| Check or missing evidence | Result | Why it matters |
|---|---|---|

## Decision needed

| Finding | Recommended choice | Reason | User decision |
|---|---|---|---|

Available choices: code; primary specs; dependency specs; mixed finding IDs; selected map maintenance; no update.

<!-- Only when mapping drift exists. -->
## Mapping drift

| Contract | Existing map | Observed spec | Proposed action | Decision |
|---|---|---|---|---|

<!-- Only when resuming or evidence changed. -->
## Resume and drift log

| Checked at | Code/MR change | Page-version change | Action |
|---|---|---|---|

## Resolution log

Append decisions, changes, version/commit transitions, focused verification, deferrals, and delivery state. Preserve original findings.
```

## Editorial check

- The first screen gives the conclusion and decision, not methodology.
- Each paragraph carries one idea; every claim names a concrete artifact, behavior, or consequence.
- Evidence appears once and is referenced by finding ID elsewhere.
- Headings, sentences, and terminology sound natural in the chosen language.
- There are no empty sections, generic cautions, AI self-reference, or pasted tool output.
