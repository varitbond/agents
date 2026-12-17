---
name: confluence
description: "Use before any Confluence read or write, or when a wiki link must be resolved, even if the user only says 'put this on the wiki' or 'เอาขึ้น wiki ให้หน่อย'. Operate Atlassian wikis end-to-end through either supported MCP server - the official Rovo remote MCP server (OAuth; read/search/graph surface) or mcp-atlassian (open-source; hosted or local stdio with an API token; full page CRUD): detect the live surface, resolve sites/shortlinks, search and read pages, author pages whose code blocks and diagrams render, update safely, and fall back when the organization blocks MCP writes. Not for Jira issues."
---

# Confluence via MCP: Rovo and mcp-atlassian

Two servers, one method. **mcp-atlassian** (open-source, self-hosted or hosted over streamable HTTP) carries full page CRUD, comments, labels, attachments, templates, restrictions. **Rovo MCP server** (Atlassian-hosted remote MCP, `https://mcp.atlassian.com/v1/mcp/authv2`, OAuth 2.1) is richest for reads and cross-product graphs. They complement: Rovo for graph/relationship reads, mcp-atlassian for anything that writes. Guides: <https://support.atlassian.com/atlassian-rovo-mcp-server/docs/getting-started-with-the-atlassian-remote-mcp-server/> and <https://github.com/sooperset/mcp-atlassian>.

**Scope:** drive a configured wiki connection and author content that renders - not a Confluence user guide; targets are whatever the credentials reach.

## Detect the live surface before the first call

Read the connected tool names first; the registered server *name* is arbitrary, only the tool style identifies the server:

| Tool-name shape | Server | Addressing |
| --- | --- | --- |
| `getConfluencePage`, `searchConfluenceUsingCql`, `getAccessibleAtlassianResources`, `fetch`, `getTeamworkGraph*` (camelCase) | Rovo | every call takes a `cloudId`; sites discoverable |
| `confluence_*`, `jira_*` (snake_case) | mcp-atlassian | one site pinned at connect; no cloudId, title+space lookups |

Rovo write tools surface only when the OAuth grant carries write scopes and the account enables them - enumerate before promising a write. mcp-atlassian always carries full CRUD. Neither hot-loads: a server registered mid-session appears only after the session restarts.

## Connect and authenticate

Use what is already connected. If nothing is, set up Rovo for reads, or mcp-atlassian over local stdio for full CRUD. Never register a third-party hosted endpoint: it would receive the user's API token.

**Rovo.** Register the endpoint as an HTTP MCP server in any MCP-compatible client; the hands-off path is Atlassian's self-setup prompt, verbatim:

```text
Set up Atlassian Rovo MCP for this agent using the official setup guide at
https://support.atlassian.com/atlassian-rovo-mcp-server/docs/getting-started-with-the-atlassian-remote-mcp-server/
and the MCP server URL https://mcp.atlassian.com/v1/mcp/authv2.
Then start the Atlassian MCP authentication flow so I can sign in.
```

Or declare it directly - first call triggers a one-time browser OAuth sign-in:

```json
{ "mcpServers": { "atlassian": { "url": "https://mcp.atlassian.com/v1/mcp/authv2" } } }
```

**mcp-atlassian, local stdio.** `uvx mcp-atlassian` with env credentials - Cloud: `CONFLUENCE_URL`, `CONFLUENCE_USERNAME` (account email), `CONFLUENCE_API_TOKEN`; Server/DC: `CONFLUENCE_URL` + `CONFLUENCE_PERSONAL_TOKEN`. Jira half optional (`JIRA_*` twins).

## Resolve before you act

1. Unknown site (Rovo only): `getAccessibleAtlassianResources` for reachable `cloudId`s; every other Rovo call takes one. mcp-atlassian sees exactly one site - no site step.
2. Shortlink (`.../wiki/x/<encoded>`)? Rovo: pass the encoded part as `pageId` to `getConfluencePage`; mcp-atlassian: pass the whole URL as `page_id` to `confluence_get_page` - no redirect chase either way.
3. Content discovery: Rovo `search` (natural language across products) first, `searchConfluenceUsingCql` when precision matters (`type = page AND ancestor = <id>`, `space.title ~ ...`); mcp-atlassian `confluence_search` takes simple terms (siteSearch, text fallback) or full CQL. Escape inner quotes with backslashes in CQL.
4. Structured reads: Rovo `getConfluencePage` (`contentFormat`: `markdown` cheap scans, `html` fidelity, `adf` programmatic), children via `getConfluencePageDescendants`, comments via the comment tools; mcp-atlassian `confluence_get_page` (numeric id, URL, or tiny link - or `title` + `space_key`; `convert_to_markdown: false` returns stored HTML), tree via `confluence_get_space_page_tree`.
5. One-shot metadata (Rovo only): `fetch` with an ARI (`ari:cloud:confluence:<cloudId>:page/<id>`), or `getTeamworkGraphContext` -> `getTeamworkGraphObject` for what links *to* the page (PRs, issues, deployments).

## Route operations by capability

Writes default to mcp-atlassian (fuller surface, first-class storage macros); Rovo writes only when it is the sole connected server and exposes them:

| Operation | Rovo | mcp-atlassian |
| --- | --- | --- |
| Sites / cloudIds | `getAccessibleAtlassianResources` | n/a - pinned at connect |
| Semantic / CQL search | `search` - `searchConfluenceUsingCql` | `confluence_search` |
| Read page | `getConfluencePage` (markdown/html/adf) | `confluence_get_page` (markdown; `convert_to_markdown: false` for stored HTML) |
| Space tree, children | `getConfluenceSpaces` - `getConfluencePageDescendants` - `getPagesInConfluenceSpace` | `confluence_get_space_page_tree` - `confluence_get_page_children` |
| Comments read | footer/inline/comment-children tools | `confluence_get_comments` - `confluence_get_inline_comments` |
| Comments write | (only if granted) | `confluence_add_comment` - `confluence_reply_to_comment` - `confluence_add_inline_comment` |
| Create / update page | (only if granted) | `confluence_create_page` - `confluence_update_page` - `confluence_update_page_section` |
| Move / copy / delete | (only if granted) | `confluence_move_page` - `confluence_copy_page` - `confluence_delete_page` |
| Labels, attachments | - | `confluence_get_labels`/`add_label`; get/upload/download/delete attachment tools |
| Templates | - | `confluence_list_page_templates` - `confluence_create_page_from_template` |
| Restrictions, views, history | - | restriction tools - `confluence_get_page_views` - `confluence_get_page_history` - `confluence_get_page_diff` |
| Cross-product graph (PRs/issues -> page) | `getTeamworkGraphContext` -> `getTeamworkGraphObject` | - |
| ARI one-shot metadata | `fetch` | - |
| User lookup | `lookupJiraAccountId` | `confluence_search_user` |

## Author pages that render

Write a new page in English unless the user asks for another language; when updating, keep the page's existing language.

Each server round-trips a different format:

- **Rovo: `html` contentFormat** - round-trip safe and the only form the remote server accepts; legacy storage-format `<ac:structured-macro>` markup is rejected. Panels/status/expands/layouts use Confluence-HTML data-type nodes - follow the editor contract, never raw wiki markup.
- **mcp-atlassian: `content_format: storage`** (raw XHTML) for macro-bearing pages; `wiki` for quick structural pages; `markdown` (default) only for simple content. On update pass the current `title` (a different title renames) and set `version_comment` - versions bump server-side. `confluence_update_page_section` (heading_text + new_content) rewrites one section's body without touching the rest - lowest-blast-radius path for large pages.

Rules paid for by real breakage, on both servers. Read the reference when its trigger fires:

| Trigger | Read |
| --- | --- |
| Authoring an endpoint or spec page | [page-template](references/page-template.md): section order, column sets, content rules, diagram encoder |
| Updating a published page | [page-updates](references/page-updates.md): baseline diff, `#changeN` markers, Change logs row |
| The page belongs to a "BFF API Specification" family | [page-family-variants](references/page-family-variants.md): its own skeleton |
| A large page, macros, or diagrams; a failed write; a read that looks wrong | [writing-failure-modes](references/writing-failure-modes.md): symptom, cause, defense |

- **Match a live sibling first.** Decode one page of the same family and copy its structure; it outranks the template.
- **Collapsed macro signatures are rendered form, never source.** A read returns `wide4000json{`, not the macro body; re-fence every sample you re-author.
- **Section updates are boundary-blind** past the headings the matcher recognizes: a miss can eat everything to the end of the page. Diff (n-1)->n after every section write.
- **Diagrams are PlantUML** through the instance's macro; a bare `<pre><code>@startuml...` never renders, and Mermaid fences never publish. Encode `data` with the template's gated encoder and get `GATE OK` before publishing, because a blank diagram is invisible on re-read.
- **An update must be visible in the page**, not only in version history: `#changeN` markers plus one Change logs row for the round.
- **Large inline bodies corrupt in transit.** Send writes one call per message, and move up to `content_file` staged inside the workspace.
- **Body reads that collapse to `<<ccr:…>>` pointers** are deterministic: two identical retries at most, then the fallbacks in writing-failure-modes. Never rebuild a body from excerpts or memory.

**Publish-then-prove.** After any write, re-fetch and confirm the stored body contains what you intended (macro wrappers present, sources escaped): Rovo `getConfluencePage(contentFormat="html")`, mcp-atlassian `confluence_get_page(convert_to_markdown: false)`. When the read-back is truncated or collapsed, probe as writing-failure-modes describes. Say that a diagram paints only when someone saw it in a browser.

## Safety

Creating/updating/deleting pages is a hard-to-undo external write: hold the `AUTH:` gate - quote authorization for the specific page, and list the write under `OWED:` when you have none. Read [write-mechanisms](references/write-mechanisms.md) before the first write: it covers the order to try, the org-level block, and the copy-paste fallbacks. Deletion (`confluence_delete_page`) has no MCP undo - recovery is UI-only and retention-bound; on a permission error, **repurpose** the page (rename + blank body + pointer note) and flag it for manual cleanup.
