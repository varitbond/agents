#!/usr/bin/env python3
"""Collect bounded, read-only Git context for a spec-code review."""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any


DEFAULT_TIMEOUT_SECONDS = 10.0
MAX_TIMEOUT_SECONDS = 120.0


class GitContextError(RuntimeError):
    """A safe, user-facing Git context failure."""


def git(
    repo: Path,
    *args: str,
    required: bool = True,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(repo), *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GitContextError(f"git command failed: {exc}") from exc
    if result.returncode != 0:
        if not required:
            return None
        detail = result.stderr.strip().splitlines()
        message = detail[-1] if detail else "unknown git error"
        raise GitContextError(message)
    return result.stdout.strip()


def path_count(raw: str | None) -> int:
    if not raw:
        return 0
    return len([value for value in raw.split("\0") if value])


def collect_context(
    repository: str,
    target: str | None = None,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    if not math.isfinite(timeout) or timeout <= 0 or timeout > MAX_TIMEOUT_SECONDS:
        raise GitContextError(
            f"timeout must be greater than 0 and at most {MAX_TIMEOUT_SECONDS:g} seconds"
        )
    requested = Path(repository).resolve()
    root_raw = git(requested, "rev-parse", "--show-toplevel", timeout=timeout)
    if not root_raw:
        raise GitContextError("cannot resolve repository root")
    root = Path(root_raw)

    head = git(root, "rev-parse", "HEAD", required=False, timeout=timeout)
    if not head:
        raise GitContextError("repository has no HEAD commit")
    branch = git(
        root,
        "symbolic-ref",
        "--quiet",
        "--short",
        "HEAD",
        required=False,
        timeout=timeout,
    )
    upstream = git(
        root,
        "rev-parse",
        "--abbrev-ref",
        "--symbolic-full-name",
        "@{upstream}",
        required=False,
        timeout=timeout,
    )
    upstream_sha = (
        git(root, "rev-parse", "@{upstream}^{commit}", required=False, timeout=timeout)
        if upstream
        else None
    )

    target_sha = None
    merge_base = None
    review_diff_spec = None
    if target:
        if target.startswith("-"):
            raise GitContextError("target ref cannot start with '-'")
        target_sha = git(
            root,
            "rev-parse",
            "--verify",
            f"{target}^{{commit}}",
            timeout=timeout,
        )
        merge_base = git(root, "merge-base", target_sha or "", head, timeout=timeout)
        review_diff_spec = f"{merge_base}...{head}"

    staged = git(root, "diff", "--cached", "--name-only", "-z", timeout=timeout)
    unstaged = git(root, "diff", "--name-only", "-z", timeout=timeout)
    untracked = git(
        root,
        "ls-files",
        "--others",
        "--exclude-standard",
        "-z",
        timeout=timeout,
    )
    conflicts = git(
        root,
        "diff",
        "--name-only",
        "--diff-filter=U",
        "-z",
        timeout=timeout,
    )

    counts = {
        "staged": path_count(staged),
        "unstaged": path_count(unstaged),
        "untracked": path_count(untracked),
        "conflicts": path_count(conflicts),
    }
    return {
        "repositoryRoot": str(root),
        "sourceRef": branch or "HEAD",
        "headSha": head,
        "upstreamRef": upstream,
        "upstreamSha": upstream_sha,
        "targetRef": target,
        "targetSha": target_sha,
        "mergeBase": merge_base,
        "diffBaseSha": merge_base,
        "diffHeadSha": head if merge_base else None,
        "reviewDiffSpec": review_diff_spec,
        "outgoingCommitRange": (
            f"{upstream_sha}..{head}" if upstream_sha and head and upstream_sha != head else None
        ),
        "isShallow": git(root, "rev-parse", "--is-shallow-repository", timeout=timeout) == "true",
        "worktree": {**counts, "dirty": any(counts.values())},
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--repo", default=".", help="repository path; defaults to current directory")
    root.add_argument("--target", help="existing target ref used to calculate the merge-base range")
    root.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT_SECONDS,
        help=f"per-command timeout in seconds, up to {MAX_TIMEOUT_SECONDS:g}",
    )
    root.add_argument("--pretty", action="store_true", help="pretty-print JSON")
    return root


def main() -> int:
    args = parser().parse_args()
    try:
        context = collect_context(args.repo, args.target, args.timeout)
    except GitContextError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.pretty:
        print(json.dumps(context, indent=2, sort_keys=True))
    else:
        print(json.dumps(context, separators=(",", ":"), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
