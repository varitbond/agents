# Alignment Model

Compare atomic contract facts, not whole files or pages. Use the following dimensions when applicable.

| Dimension | Code evidence | Specification evidence |
|---|---|---|
| Identity and routing | service, method/path, handler registration, topic/queue, version | title, endpoint/event metadata, version and scope |
| Inputs | headers, path/query fields, payload/event schema, validation, defaults | request/event tables, examples, constraints |
| Mapping | source expressions, transformations, omission/null/default rules | field-to-field mapping and notes |
| Processing | branches, ordering, retries, idempotency, timeouts, concurrency | rules and sequence/activity diagrams |
| Dependencies | called endpoints/topics, contracts, config, client models | dependency links, interface descriptions, linked specs |
| State and data | transitions, persistence, cache, migration, transaction boundaries | state tables, lifecycle rules, data model |
| Outputs and effects | response/event, status/error mapping, notifications, audit and metrics | response/event contract, error catalog, side effects |
| Operations | feature flags, environment behavior, failure handling, observability | deployment/operational rules and environment notes |

## Statuses

| Status | Meaning |
|---|---|
| `aligned` | Code and applicable spec make the same material claim. |
| `code-ahead` | Evidence shows implemented behavior is newer or intentionally changed while specs still describe the prior contract. |
| `spec-ahead` | Evidence shows an approved/current spec defines behavior not yet implemented or implemented incorrectly. |
| `mutual-conflict` | The sources disagree and neither direction can be established safely, or each contains different newer facts. |
| `not-covered` | Changed behavior has no discovered specification coverage. |
| `ambiguous` | Multiple pages/versions or unclear language prevent a defensible comparison. |
| `unavailable` | A required source exists or is expected but could not be read. |

Do not use `aligned` merely because no difference was noticed. State the facts checked and evidence coverage.

## Wrong owner

When the page assigns the contract to a different service than the repository under review, report that first as `mutual-conflict` and say so in the title: field-level findings beneath it are probably moot. A sibling repository that already implements the contract is the strongest evidence, but reading it still needs access the user has granted.

## Confidence

- **High:** executable code plus current exact page/version and corroborating tests, change history, or provider metadata.
- **Medium:** direct code/page evidence exists but directionality or a dependent runtime detail is inferred.
- **Low:** incomplete range, inaccessible dependencies, similar-title page selection, stale local refs, or behavior inferred from names alone.

## Severity

- **P0:** imminent catastrophic loss, security exposure, or broad production outage.
- **P1:** likely incorrect production behavior, breaking contract, corrupt state, or critical control failure.
- **P2:** material drift that can mislead implementation/integration or leave a meaningful path unverified.
- **P3:** low-risk documentation precision, example, or maintainability issue with no current behavioral failure.

Severity describes impact, not whether code or spec should win.

## Direction versus authority

`code-ahead` and `spec-ahead` describe evidence order, not which artifact should win. A newer commit or page version can still be wrong, incomplete, or unapproved. Record decision authority separately as `undetermined`, `user-selected-code`, `user-selected-primary-spec`, `user-selected-dependency-spec`, or `mixed-by-finding`.

## Finding evidence rules

Each finding must include:

- one atomic claim;
- affected API/event/flow and dependency chain;
- exact code location and current ref/SHA;
- exact page ID, version, and section, or the explicit absence/access failure;
- observed difference and plausible impact;
- status, severity, confidence, reason for directionality, and decision authority;
- candidate code/spec/dependency actions and verification needed.

Keep direct evidence, inference, and recommendation visibly separate.
