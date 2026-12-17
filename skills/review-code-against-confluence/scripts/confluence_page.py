#!/usr/bin/env python3
"""Guarded Confluence Cloud page read/update fallback using environment credentials."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import os
import re
import stat
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


PAGE_ID_RE = re.compile(r"(?:^|/pages/)(\d+)(?:/|$)")
MAX_RESPONSE_BYTES = 25 * 1024 * 1024
MAX_BODY_BYTES = 25 * 1024 * 1024
MAX_TIMEOUT_SECONDS = 120.0
OAUTH_API_PATH_RE = re.compile(r"/ex/confluence/[^/]+/wiki/api/v2")


class ConfluenceError(RuntimeError):
    """A safe, user-facing Confluence client failure."""


class RejectRedirects(urllib.request.HTTPRedirectHandler):
    """Do not forward authorization headers to redirected locations."""

    def redirect_request(
        self,
        request: urllib.request.Request,
        file_pointer: Any,
        code: int,
        message: str,
        headers: Any,
        new_url: str,
    ) -> None:
        raise ConfluenceError(
            f"Confluence returned HTTP {code} redirect; configure the exact API root instead"
        )


def page_id_from(source: str) -> str:
    if source.isdigit():
        return source
    parsed = urllib.parse.urlparse(source)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ConfluenceError("source must be a numeric page ID or an absolute Confluence page URL")
    if parsed.username or parsed.password:
        raise ConfluenceError("source URL must not contain credentials")
    try:
        parsed.port
    except ValueError as exc:
        raise ConfluenceError("source URL contains an invalid port") from exc
    match = PAGE_ID_RE.search(parsed.path)
    if not match:
        raise ConfluenceError("source must be a numeric page ID or a Confluence page URL")
    return match.group(1)


def validated_root(raw: str, variable: str) -> str:
    if not raw:
        raise ConfluenceError(f"{variable} is required")
    raw = raw.strip().rstrip("/")
    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or not parsed.hostname:
        raise ConfluenceError(f"{variable} must be an absolute HTTP(S) URL")
    if parsed.username or parsed.password:
        raise ConfluenceError(f"{variable} must not contain credentials")
    if parsed.query or parsed.fragment:
        raise ConfluenceError(f"{variable} must not contain a query or fragment")
    try:
        parsed.port
    except ValueError as exc:
        raise ConfluenceError(f"{variable} contains an invalid port") from exc
    if parsed.scheme == "http" and parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ConfluenceError("use HTTPS except for a local test server")
    return raw


def origin(raw: str) -> tuple[str, str, int | None]:
    parsed = urllib.parse.urlparse(raw)
    scheme = parsed.scheme.lower()
    port = parsed.port
    if port is None:
        port = 443 if scheme == "https" else 80 if scheme == "http" else None
    return scheme, (parsed.hostname or "").lower(), port


def api_root() -> str:
    bearer = os.environ.get("CONFLUENCE_BEARER_TOKEN", "")
    if bearer:
        root = validated_root(os.environ.get("CONFLUENCE_API_ROOT", ""), "CONFLUENCE_API_ROOT")
        parsed = urllib.parse.urlparse(root)
        if (
            parsed.hostname != "api.atlassian.com"
            or not OAUTH_API_PATH_RE.fullmatch(parsed.path.rstrip("/"))
            or parsed.port not in {None, 443}
        ):
            raise ConfluenceError(
                "CONFLUENCE_API_ROOT must be "
                "https://api.atlassian.com/ex/confluence/<cloud-id>/wiki/api/v2"
            )
        return root

    base = validated_root(os.environ.get("CONFLUENCE_BASE_URL", ""), "CONFLUENCE_BASE_URL")
    if urllib.parse.urlparse(base).path.rstrip("/") not in {"", "/wiki"}:
        raise ConfluenceError("CONFLUENCE_BASE_URL must be a site URL with no path or /wiki")
    root = base if base.endswith("/wiki") else f"{base}/wiki"
    return f"{root}/api/v2"


def page_id_for_configured_site(source: str) -> str:
    page_id = page_id_from(source)
    if source.isdigit():
        return page_id

    source_origin = origin(source)
    if os.environ.get("CONFLUENCE_BEARER_TOKEN", ""):
        site = os.environ.get("CONFLUENCE_SITE_URL", "")
        if not site:
            raise ConfluenceError(
                "set CONFLUENCE_SITE_URL to validate a page URL in bearer mode, "
                "or use a verified numeric page ID"
            )
        site = validated_root(site, "CONFLUENCE_SITE_URL")
    else:
        site = validated_root(os.environ.get("CONFLUENCE_BASE_URL", ""), "CONFLUENCE_BASE_URL")
    if urllib.parse.urlparse(site).path.rstrip("/") not in {"", "/wiki"}:
        raise ConfluenceError("configured Confluence site URL must have no path or /wiki")
    if source_origin != origin(site):
        raise ConfluenceError("page URL origin does not match the configured Confluence site")
    return page_id


def request_headers() -> dict[str, str]:
    headers = {"Accept": "application/json"}
    bearer = os.environ.get("CONFLUENCE_BEARER_TOKEN", "")
    email = os.environ.get("CONFLUENCE_EMAIL", "")
    token = os.environ.get("CONFLUENCE_API_TOKEN", "")
    if bearer:
        headers["Authorization"] = f"Bearer {bearer}"
    elif email and token:
        encoded = base64.b64encode(f"{email}:{token}".encode("utf-8")).decode("ascii")
        headers["Authorization"] = f"Basic {encoded}"
    else:
        raise ConfluenceError(
            "set CONFLUENCE_BEARER_TOKEN or both CONFLUENCE_EMAIL and CONFLUENCE_API_TOKEN"
        )
    return headers


def ensure_authorized_url(url: str) -> None:
    root = api_root()
    parsed_url = urllib.parse.urlparse(url)
    parsed_root = urllib.parse.urlparse(root)
    root_path = parsed_root.path.rstrip("/")
    if origin(url) != origin(root) or not (
        parsed_url.path == root_path or parsed_url.path.startswith(f"{root_path}/")
    ):
        raise ConfluenceError("request URL is outside the configured Confluence API root")


def safe_network_reason(reason: Any) -> str:
    rendered = " ".join(str(reason).split())
    return rendered[:200] if rendered else type(reason).__name__


def validated_timeout(timeout: float) -> float:
    if not math.isfinite(timeout) or not 0 < timeout <= MAX_TIMEOUT_SECONDS:
        raise ConfluenceError(
            f"timeout must be greater than 0 and at most {MAX_TIMEOUT_SECONDS:g} seconds"
        )
    return timeout


def call_json(
    method: str,
    url: str,
    timeout: float,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    timeout = validated_timeout(timeout)
    ensure_authorized_url(url)
    headers = request_headers()
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    opener = urllib.request.build_opener(RejectRedirects())
    try:
        with opener.open(request, timeout=timeout) as response:
            ensure_authorized_url(response.geturl())
            raw = response.read(MAX_RESPONSE_BYTES + 1)
    except urllib.error.HTTPError as exc:
        exc.close()
        raise ConfluenceError(f"Confluence returned HTTP {exc.code}") from exc
    except urllib.error.URLError as exc:
        raise ConfluenceError(f"Confluence request failed: {safe_network_reason(exc.reason)}") from exc
    if len(raw) > MAX_RESPONSE_BYTES:
        raise ConfluenceError("Confluence response exceeds the 25 MiB safety limit")
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ConfluenceError("Confluence returned a non-JSON response") from exc
    if not isinstance(value, dict):
        raise ConfluenceError("Confluence returned an unexpected JSON shape")
    return value


def read_page(page_id: str, timeout: float) -> dict[str, Any]:
    return call_json(
        "GET",
        f"{api_root()}/pages/{page_id}?body-format=storage",
        timeout,
    )


def version_number(page: dict[str, Any]) -> int:
    value = page.get("version")
    number = value.get("number") if isinstance(value, dict) else None
    if not isinstance(number, int) or isinstance(number, bool):
        raise ConfluenceError("page response has no integer version.number")
    return number


def storage_value(page: dict[str, Any]) -> str:
    body = page.get("body")
    if not isinstance(body, dict):
        raise ConfluenceError("page response has no body")
    storage = body.get("storage")
    if isinstance(storage, dict) and isinstance(storage.get("value"), str):
        return storage["value"]
    if isinstance(body.get("value"), str):
        return body["value"]
    raise ConfluenceError("page response has no storage body value")


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def write_private_text(destination: str, rendered: str) -> None:
    target = Path(destination)
    parent = target.parent
    if not parent.is_dir():
        raise ConfluenceError(f"output directory does not exist: {parent}")
    descriptor, temporary = tempfile.mkstemp(prefix=f".{target.name}.", dir=parent)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            descriptor = -1
            handle.write(rendered)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
        os.chmod(target, 0o600)
    except Exception:
        if descriptor >= 0:
            os.close(descriptor)
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def write_json(value: dict[str, Any], destination: str | None) -> None:
    rendered = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if destination:
        write_private_text(destination, rendered)
    else:
        sys.stdout.write(rendered)


def read_body_file(source: str) -> str:
    path = Path(source)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise ConfluenceError(f"cannot open body file safely: {exc}") from exc
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ConfluenceError("body file must be a regular file")
        with os.fdopen(descriptor, "rb") as handle:
            descriptor = -1
            raw = handle.read(MAX_BODY_BYTES + 1)
    finally:
        if descriptor >= 0:
            os.close(descriptor)
    if len(raw) > MAX_BODY_BYTES:
        raise ConfluenceError("body file exceeds the 25 MiB safety limit")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ConfluenceError("body file must be valid UTF-8") from exc


def command_read(args: argparse.Namespace) -> int:
    page = read_page(page_id_for_configured_site(args.source), args.timeout)
    write_json(page, None if args.stdout else args.output)
    return 0


def command_update(args: argparse.Namespace) -> int:
    page_id = page_id_for_configured_site(args.source)
    current = read_page(page_id, args.timeout)
    if str(current.get("id", "")) != page_id:
        raise ConfluenceError("page response identity does not match the requested page")
    current_version = version_number(current)
    if current_version != args.expected_version:
        raise ConfluenceError(
            f"version mismatch: expected {args.expected_version}, current is {current_version}"
        )
    title = current.get("title")
    status = current.get("status")
    space_id = current.get("spaceId")
    if not isinstance(title, str) or not title:
        raise ConfluenceError("page response has no title")
    if not isinstance(status, str) or not status:
        raise ConfluenceError("page response has no valid status")
    if not isinstance(space_id, str) or not space_id:
        raise ConfluenceError("page response has no valid spaceId")
    body_value = read_body_file(args.body_file)
    payload: dict[str, Any] = {
        "id": page_id,
        "status": status,
        "title": title,
        "body": {"representation": "storage", "value": body_value},
        "version": {"number": current_version + 1, "message": args.message},
    }
    payload["spaceId"] = space_id
    parent_id = current.get("parentId")
    if isinstance(parent_id, str) and parent_id:
        payload["parentId"] = parent_id

    plan = {
        "apply": bool(args.apply),
        "pageId": page_id,
        "title": title,
        "currentVersion": current_version,
        "nextVersion": current_version + 1,
        "bodyBytes": len(body_value.encode("utf-8")),
        "bodySha256": sha256_text(body_value),
        "parentId": parent_id if isinstance(parent_id, str) and parent_id else None,
    }
    if not args.apply:
        write_json(plan, None)
        return 0

    call_json("PUT", f"{api_root()}/pages/{page_id}", args.timeout, payload)
    stored = read_page(page_id, args.timeout)
    stored_body = storage_value(stored)
    stored_parent_id = stored.get("parentId")
    stored_space_id = stored.get("spaceId")
    stored_version = version_number(stored)
    verification_failures: list[str] = []
    if str(stored.get("id", "")) != page_id:
        verification_failures.append("page identity changed")
    if stored.get("title") != title:
        verification_failures.append("page title changed")
    if stored_parent_id != parent_id:
        verification_failures.append("page parent changed")
    if stored_space_id != space_id:
        verification_failures.append("page space changed")
    if stored_version != current_version + 1:
        verification_failures.append("version did not advance exactly once")
    result = {
        **plan,
        "storedVersion": stored_version,
        "storedBodySha256": sha256_text(stored_body),
        "bodyExactMatch": stored_body == body_value,
        "identityPreserved": not verification_failures,
        "verificationFailures": verification_failures,
    }
    write_json(result, None)
    if verification_failures:
        raise ConfluenceError("post-write identity or version verification failed")
    return 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--timeout", type=float, default=30.0, help="request timeout in seconds")
    commands = root.add_subparsers(dest="command", required=True)

    read = commands.add_parser("read", help="read the current page with storage body")
    read.add_argument("source", help="numeric page ID or Confluence page URL")
    read_destination = read.add_mutually_exclusive_group(required=True)
    read_destination.add_argument("--output", help="write private JSON to this path")
    read_destination.add_argument(
        "--stdout",
        action="store_true",
        help="explicitly print the full page JSON to stdout",
    )
    read.set_defaults(handler=command_read)

    update = commands.add_parser("update", help="preview or apply a version-guarded update")
    update.add_argument("source", help="numeric page ID or Confluence page URL")
    update.add_argument("--body-file", required=True, help="UTF-8 storage-format body file")
    update.add_argument("--expected-version", required=True, type=int)
    update.add_argument("--message", required=True, help="Confluence version message")
    update.add_argument("--apply", action="store_true", help="perform the update; default is dry-run")
    update.set_defaults(handler=command_update)
    return root


def main() -> int:
    args = parser().parse_args()
    try:
        return args.handler(args)
    except (ConfluenceError, OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
