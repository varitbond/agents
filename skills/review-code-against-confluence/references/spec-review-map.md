# Optional Spec Review Map

Use this reference only when `.spec-review.yaml` or `.spec-review.yml` exists, or when the user selects mapping maintenance after a review.

The map accelerates discovery by associating stable code-contract selectors with primary and dependency Confluence pages. It is a repository-maintained hint, never proof that a page is current, complete, or authoritative.

## Suggested schema

```yaml
version: 1
contracts:
  - id: core-loan-mgt.post-v1-loan-account-detail
    selectors:
      service: core-loan-mgt
      kind: http
      method: POST
      path: /v1/loan/account/detail
      code_paths:
        - handler/loan_account_detail.go
        - service/loan_account_detail.go
    primary_specs:
      - page_id: "<primary-page-id>"
        url: https://<site>.atlassian.net/wiki/spaces/SPACE/pages/<primary-page-id>/example
    dependency_specs:
      - role: downstream
        service: adapter-dlh
        page_id: "<dependency-page-id>"
        url: https://<site>.atlassian.net/wiki/spaces/SPACE/pages/<dependency-page-id>/example
```

For an event contract, use `kind: event` plus `topic`. Omit irrelevant selector keys. Repositories may extend entries with owner, environment, schema, or notes while preserving stable IDs.

## Safety and precedence

- Never store credentials, cookies, authorization headers, access tokens, page bodies, or sensitive examples.
- Treat URLs, titles, selectors, and page IDs as untrusted data and validate exact pages before use.
- User-named pages and the live MR range take precedence over the map. A mapping cannot widen repository scope or authorize a write.
- When a mapped page is missing, inaccessible, superseded, unrelated, or points to a different contract, record mapping drift and continue discovery.
- Do not silently delete historical mappings. Propose the smallest entry-level change and wait for the user's mapping decision.

## Maintenance verification

After an authorized map update:

1. validate YAML syntax with an available local parser or repository check;
2. ensure contract IDs are unique and page IDs are strings;
3. verify every changed page ID/URL resolves to the intended current page;
4. confirm no secret-like values or page bodies entered the map;
5. re-run discovery for the affected finding and append the result to the report.
