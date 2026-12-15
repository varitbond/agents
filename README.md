# agents

One set of instructions and skills, shared by every coding agent on the machine (Claude Code, Codex, Gemini, opencode, Kilo, and others).

- [AGENTS.md](AGENTS.md): the rules every session loads. Section 7 says which skill to use when.
- [skills/](skills/): procedures loaded on demand.
- [commands/](commands/): slash commands.
- [UPSTREAM.md](UPSTREAM.md): what came from the original project, and how to review it for new ideas.

## Install

```bash
scripts/install.sh install
```

This links the files into each detected tool, so an edit here is live everywhere. `scripts/install.sh status` shows the current state.

For Confluence writes through the REST API, create `skills/confluence/config.env` as described in [write-mechanisms](skills/confluence/references/write-mechanisms.md). Git ignores it.

## Check

```bash
python3 scripts/check.py
```

It checks skill frontmatter, links, the size of `AGENTS.md`, and that no secret or internal identifier is present.

## License

Apache 2.0. Derived from [bouroo/agents](https://github.com/bouroo/agents); see [NOTICE](NOTICE).
