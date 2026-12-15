# Standard Review and Decision Workflow

The entrypoint triage has selected standard mode. Reuse its Git metadata and patch evidence; do not repeat completed discovery.

Read [../references/safe-review-inputs.md](../references/safe-review-inputs.md) before untracked/broad repository content, MR text, Confluence, or other external/tool content.

## 1. Confirm the evidence baseline

Record repository root, worktree state, selected scope, source/target refs and SHAs, merge base, upstream/outgoing commit range, provider, and MR/PR identity. Treat the helper's `reviewDiffSpec` only as a `git diff` endpoint expression; use `diffBaseSha` and `diffHeadSha` for other commands. Distinguish the target merge-base diff from the outgoing push delta and mutable staged/unstaged/untracked state.

For whole-repository scope, inventory externally visible contracts at the selected ref/SHA in bounded batches; exclude irrelevant generated/vendor/build trees and maintain coverage by package or contract. Never claim full coverage from sampling.

When resuming, compare source/target SHAs, worktree state, MR metadata, and page versions with the report. Mark stale conclusions `superseded`; preserve rather than overwrite them.

## 2. Build the impact graph

From the complete patch or repository inventory, trace only material edges:

- changed endpoints, handlers, use cases, ports/adapters, topics, jobs, commands, and feature/config keys;
- request/response/event/state/database/cache/error contracts and mapping/default/null rules;
- actual registrations, imports, callers/callees, shared interfaces/models, producers/consumers;
- relevant migrations, generated clients, deployment/runtime configuration, observability, and tests.

Record why each indirect artifact is included. Search changed identifiers in one batched pass where possible; avoid repeated per-file scans. For large patches, inspect bounded chunks and retain normalized contract facts rather than repeatedly carrying raw patch text. Read only repository guidance that applies to affected paths.

## 3. Discover the minimum specification graph

Use this order and stop when every affected contract is covered or explicitly unresolved:

1. user/MR URLs or page IDs;
2. `.spec-review.yaml`/`.yml` and repository contract metadata;
3. exact service plus method/path, event topic, command, schema, or stable identifier search;
4. functional links from confirmed pages;
5. participating upstream/downstream contract pages.

When step 3 finds nothing, take the ticket key from the branch name or commit subjects: the ticket often names the endpoint or links the page. Before trusting a title pattern, open two sibling pages to learn the space's naming convention. Confirm the service name and endpoint on the page itself before comparing against it.

If a spec map exists, read [../references/spec-review-map.md](../references/spec-review-map.md). It is a hint, not authority; defer map edits to the decision gate.

Classify pages as primary, dependency, shared policy/schema, contextual, duplicate, superseded, or unrelated. Follow only links capable of changing a conclusion. Read current versions by default; inspect history only when the target contract or directionality requires it. Dependency specifications do not expand code-repository scope.

Read [../references/confluence-access.md](../references/confluence-access.md) before Confluence access. Resolve exact IDs first, then batch independent page reads when the provider permits. Within the same review execution, fetch each page/version once and reuse its private snapshot under the same permission context. On resume or before any authorized write, re-read current metadata/version instead of assuming a cached version is still current.

## 4. Normalize and compare once

Read [../references/alignment-model.md](../references/alignment-model.md). Extract only applicable atomic contract facts; do not copy full code, page bodies, or repeated prose into context/report.

Attach code evidence as file plus line/symbol/ref and spec evidence as page ID/version/section. For diagrams, check ordering, branches, retries, states, side effects, and ownership. For mappings, trace source expression through transforms to destination, including omission/default/null behavior.

For each fact, compare code/spec/test/runtime/config evidence, determine direction without treating recency as authority, assign status/confidence/severity, and create one stable finding such as `SC-001` only when action or explicit risk tracking is needed. Keep evidence, inference, and recommendation separate.

## 5. Write a non-duplicative report

At the start of report generation, follow the entrypoint language rule: ask Thai or English once if unknown, continue preparing, and use the reply available at the report-write boundary or English when none arrived. Read [../references/report-template.md](../references/report-template.md) only now. State each fact once; reference finding IDs elsewhere instead of repeating evidence across summary, matrix, and recommendations. Include optional sections only when their condition applies.

Before presenting:

- verify refs, SHAs, paths/lines, page IDs/versions, and finding links;
- map every affected contract to evidence or a coverage gap;
- distinguish inspection, checks run, provider state, inference, and unavailable evidence;
- remove credentials, secret-bearing URLs, excess quotations, and unrelated sensitive content;
- confirm the report is outside the tracked worktree unless requested otherwise.

## 6. Stop at the decision gate

Summarize the report path, highest-risk findings, and gaps. Present only applicable choices from the entrypoint's decision menu, state that no code/spec/mapping/delivery mutation occurred, and wait.
