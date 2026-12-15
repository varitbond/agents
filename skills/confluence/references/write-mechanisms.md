# Write Mechanisms

> Read before any create or update. This file picks *how* an already-authorized write executes; it never decides *whether* to write.

## Ladder

1. **MCP write** — the default: whichever connected server exposes page writes.
2. **Guarded REST update** — only after option 1 is blocked or absent, and only after asking. It uses the user's personal API token, so it bypasses the org-level MCP gate below. Name the page, say that it bypasses the gate, and wait for a yes. It updates existing pages only.
3. **Copy-paste** — HTML or Markdown for the user to paste. Use it for creates that option 1 cannot do, or when the user declines option 2.

## The org-level gate

Every write through Atlassian's hosted MCP gateway (`mcp.atlassian.com`) can fail with:

```
Access denied: Your organization admin has not authorized the write_confluence permission.
```

Reads keep working. This is an administrator's setting, so a retry or another credential on the same gateway does not change it. Do not switch to option 2 silently.

## Guarded REST update

Use the helper bundled with [review-code-against-confluence](../../review-code-against-confluence/SKILL.md) instead of raw `curl`: it re-reads before writing, rejects an unexpected version, refuses redirects, verifies page identity after the write, and never echoes HTTP error bodies. Full contract: [confluence-access](../../review-code-against-confluence/references/confluence-access.md).

Credentials live in `config.env` in the `confluence` skill folder (gitignored, never committed): `CONFLUENCE_BASE_URL`, `CONFLUENCE_EMAIL`, `CONFLUENCE_API_TOKEN`. Never print the token. `<skills-root>` is the directory that holds the skill folders.

```bash
set -a && source <skills-root>/confluence/config.env && set +a
H=<skills-root>/review-code-against-confluence/scripts/confluence_page.py
python3 "$H" read <page-id> --output /tmp/page-<page-id>.json     # note version.number
python3 "$H" update <page-id> --body-file /tmp/page-<page-id>.storage.xml \
  --expected-version <current> --message "<change summary>"        # dry-run preview
python3 "$H" update <page-id> --body-file /tmp/page-<page-id>.storage.xml \
  --expected-version <current> --message "<change summary>" --apply
```

The body is Confluence **storage format** (restricted XHTML: no inline `style=`, CSS classes, or arbitrary attributes; macros need `<ac:...>` tags), not the HTML of the copy-paste fallback.

## Copy-paste fallbacks: match the source spec exactly

Always fetch the target/source page first (`getConfluencePage` with `contentFormat="markdown"`, or `confluence_get_page`) for the literal wording, casing, and structure; reproduce it, never guess it.

**HTML.** Confluence's paste importer only converts real rich-text HTML into native blocks, so:

- Bold every table header and first-column label: wrap `<th>` content and labels in `<strong>` (a plain `<th>` round-trips non-bold in Confluence's own export).
- Match header/label wording and casing exactly to the source's markdown export; never paraphrase or shorten.
- Check whether each sample block in the source is real fenced code (`<pre><code>`) or a single-cell table; never assume one format for all.
- No visible "language" chip above a code block: it pastes in as its own orphan block.
- The artifact holds only the target content: no banners or extra headings; instructions go in chat.
- Use real `<a href="...">` links, not visible URL text.

**Markdown.** Reproduce the fetched source's structure, tables, and wording verbatim; never restructure or reword.

Known gap: a source table row with a different column count than the rest of its table won't survive either path.
