#!/usr/bin/env python3
"""Checks for this repository. Run: python3 scripts/check.py"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
AGENTS_BUDGET = 10_000  # bytes; AGENTS.md loads into every session of every tool
DESCRIPTION_LIMIT = 1024

LINK = re.compile(r"\]\(([^)\s]+)\)")
SECRET = re.compile(r"ATATT[\w=-]{20,}|AKIA[A-Z0-9]{16}|gh[pousr]_\w{30,}|-----BEGIN [A-Z ]*PRIVATE KEY")
# Tenant hosts, wiki short links, page ids, and personal home directories.
# Numeric image names are public icon files used by drawio-hla-architect.
IDENTITY = re.compile(
    r"\b(?!(?:mcp|support|api|developer)\.)[a-z0-9-]+\.atlassian\.(?:net|com)\b"
    r"|\bwiki/x/[\w+/=-]{6,}"
    r"|\b\d{7,}\b(?!\.(?:png|svg|jpe?g|gif)\b)"
    r"|/Users/\w+", re.IGNORECASE)


def tracked():
    out = subprocess.run(
        ["git", "-C", ROOT, "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True, text=True, check=True).stdout
    return [p for p in (ROOT / n for n in out.split("\0") if n) if p.is_file()]


def frontmatter(text):
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        return None
    block = text[4:text.index("\n---\n", 4)]
    return {k.strip(): v.strip().strip('"') for k, _, v in (l.partition(":") for l in block.splitlines())}


def check(files):
    problems = []
    size = (ROOT / "AGENTS.md").stat().st_size
    if size > AGENTS_BUDGET:
        problems.append(f"AGENTS.md: {size} bytes, limit {AGENTS_BUDGET}")

    skills = {p.parent.name: p for p in files if p.match("skills/*/SKILL.md")}
    for name, path in sorted(skills.items()):
        meta = frontmatter(path.read_text())
        if meta is None:
            problems.append(f"skills/{name}: missing frontmatter")
            continue
        if meta.get("name") != name:
            problems.append(f"skills/{name}: name is {meta.get('name')!r}")
        if not 0 < len(meta.get("description", "")) <= DESCRIPTION_LIMIT:
            problems.append(f"skills/{name}: description must be 1-{DESCRIPTION_LIMIT} characters")
    routed = re.findall(r"`([a-z][a-z-]+)`", (ROOT / "AGENTS.md").read_text().split("## 7.")[1].split("## 8.")[0])
    problems += [f"AGENTS.md: routes to missing skill {n}" for n in routed if n not in skills]
    problems += [f"AGENTS.md: does not route to {n}" for n in skills if n not in routed]

    for path in files:
        rel = path.relative_to(ROOT)
        if path.name == "config.env":
            problems.append(f"{rel}: credentials file is not ignored")
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if SECRET.search(line):
                problems.append(f"{rel}:{n}: looks like a secret")
            if path.suffix == ".md":
                if hit := IDENTITY.search(line):
                    problems.append(f"{rel}:{n}: identity: {hit.group()}")
                for target in LINK.findall(line):
                    target = target.split("#")[0]
                    if target and "://" not in target and not (path.parent / target).exists():
                        problems.append(f"{rel}:{n}: broken link: {target}")
    return problems, len(skills)


if __name__ == "__main__":
    found, count = check(tracked())
    print("\n".join(found) or f"ok: {count} skills, AGENTS.md {(ROOT / 'AGENTS.md').stat().st_size} bytes")
    sys.exit(bool(found))
