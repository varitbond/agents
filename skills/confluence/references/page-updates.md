# Page updates: change logs and round markers

Read when updating a published page. An update must let a reader see the delta without opening version history: a baseline diff, `#changeN` markers in the body, and one Change logs row per round.

## Baseline diff first

- `confluence_get_page_history(page_id, version=N, convert_to_markdown=false)` returns the full stored body of a prior version. It defaults to `convert_to_markdown=true`, so always pass `false`; its `space` field returns "Unknown", which is a tool quirk.
- `confluence_get_page_diff(from_version, to_version)` answers "what did this field look like at v5" directly; prefer it to fetching and parsing a whole version.
- Those two tools belong to mcp-atlassian. Rovo may expose no version history: before editing, read the current page with `contentFormat=html`, keep that body as the baseline, and diff against it.
- Walk back until the version's timestamp precedes the current effort. That version is the baseline.
- A markdown read drops date nodes, macros, and mention ids. Read markdown to understand a page, never as the body to write back.

## N is the round, not the field

- N is the highest `#changeN` in the page's Change logs plus one. When no row has a number yet, N is the number of existing rows plus one, counting the initial row.
- One publish is one round: every marker that round adds carries the same N, however many fields changed.
- Put the marker in the **Field Name** cell of each row the round adds or edits, in the heading of a section it adds, and at the start of a sentence or note it adds. When the table has a `Change` column, put the marker there instead.
- Never mark a row the round left untouched.
- Write the marker outside code spans: `#change14` followed by the field name, not inside the field's backticks. Copy the colour styling the page's latest marker uses.
- Leave the markers of earlier rounds where they are. Remove them only when the user asks or when a new page version starts.
- A removed field is deleted from the tables, not struck through, and the Change logs row names it.

## Change logs table (`## Change logs`, page top)

| **Date** | **Update By** | **Description** | **Status** |
| --- | --- | --- | --- |
| YYYY-MM-DD | @Full Name | **#change14 — Short title**<br>what changed | DONE |

- `Date` is the edit date. `Update By` is a real mention when the account id is known, otherwise the plain name; never invent an id.
- Description: the bold marker and title, then what changed and which sections were touched. Append rows; never rewrite earlier ones.
- `Status` follows the page: usually `DONE`, or `IN REVIEW` while the change is not merged. Leave it empty when unknown.
- New API: one `Initial` row. New version on a new page: the first row says "Continued from" with a link to the old page.
- Older pages use other headings (`Change Log`, `Updated By`). Keep what the page has.

## Integrity check, part of the publish proof

After publishing, every `#changeN` in the body has a row in Change logs, and every marker that a row declares appears in the body. Rows that only record a removal are exempt, because nothing is left to mark. Any other dangling marker blocks the publish, the same as a failed `GATE OK`.
