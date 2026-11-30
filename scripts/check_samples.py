#!/usr/bin/env python3
"""Validate data/samples.json and verify every pinned sample file.

Checks, per file:
- required fields and consistent licence-tier flags (always);
- source_entry names an entry that exists in readme.md (always);
- the pinned URL downloads without redirect, with the recorded size and sha256,
  and an IFC file starts with an ISO-10303-21 header (catches Git LFS pointers),
  a BCF file is a zip archive (unless --offline).

Exit code 1 on any problem. With --report PATH, also writes a Markdown report
used by CI for the maintenance issue.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

REQUIRED = (
    "id", "name", "repository", "commit", "path", "url_pinned", "url_landing",
    "format", "schema", "discipline", "licence", "tier", "commercial_ok",
    "derivatives_ok", "attribution", "used_in", "bytes", "sha256", "verified_at",
)
TIERS = {"A", "B"}
PINNED_RE = re.compile(
    r"^https://(raw\.githubusercontent\.com|media\.githubusercontent\.com/media)/[^/]+/[^/]+/[0-9a-f]{40}/"
)
ENTRY_TITLE_RE = re.compile(r"^- \*\*(.+?)\*\*$", re.M)
USER_AGENT = "awesome-aeco-samples-check"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        raise urllib.error.HTTPError(req.full_url, code, f"redirect to {newurl}", headers, fp)


def validate_record(s: dict, entries: set[str], seen: set[str]) -> list[str]:
    errs = []
    for k in REQUIRED:
        if k not in s:
            errs.append(f"missing field `{k}`")
    sid = s.get("id", "?")
    if sid in seen:
        errs.append("duplicate id")
    seen.add(sid)
    tier = s.get("tier")
    if tier not in TIERS:
        errs.append(f"tier `{tier}` not allowed in the manifest (only A or B)")
    if s.get("commercial_ok") is not (tier in TIERS):
        errs.append("commercial_ok does not match tier")
    if s.get("derivatives_ok") is not (tier == "A"):
        errs.append("derivatives_ok does not match tier")
    if not PINNED_RE.match(s.get("url_pinned", "")):
        errs.append("url_pinned is not a raw/media GitHub URL pinned to a 40-char commit")
    elif s.get("commit") and s["commit"] not in s["url_pinned"]:
        errs.append("url_pinned does not contain `commit`")
    if s.get("source_entry") and s["source_entry"] not in entries:
        errs.append(f"source_entry `{s['source_entry']}` is not an entry in readme.md")
    if not re.fullmatch(r"[0-9a-f]{64}", s.get("sha256", "")):
        errs.append("sha256 is not a 64-char hex digest")
    return errs


def verify_download(s: dict, timeout: int) -> list[str]:
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(s["url_pinned"], headers={"User-Agent": USER_AGENT})
    try:
        with opener.open(req, timeout=timeout) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        return [f"HTTP {e.code}: {e.msg}"]
    except (urllib.error.URLError, TimeoutError) as e:
        return [f"download failed: {e}"]
    errs = []
    if len(data) != s["bytes"]:
        errs.append(f"size {len(data)} != recorded {s['bytes']}")
    digest = hashlib.sha256(data).hexdigest()
    if digest != s["sha256"]:
        errs.append(f"sha256 {digest[:12]}… != recorded {s['sha256'][:12]}…")
    head = data[:200].decode("latin-1")
    if s["format"] == "ifc" and not head.startswith("ISO-10303-21"):
        hint = " (Git LFS pointer — use the media URL)" if head.startswith("version https://git-lfs") else ""
        errs.append("not an IFC STEP file" + hint)
    if s["format"] == "bcf" and data[:2] != b"PK":
        errs.append("BCF file is not a zip archive")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--manifest", type=Path, default=Path("data/samples.json"))
    ap.add_argument("--readme", type=Path, default=Path("readme.md"))
    ap.add_argument("--offline", action="store_true", help="Skip downloads; validate the manifest only")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--report", type=Path, help="Write a Markdown problem report to this path")
    args = ap.parse_args()

    doc = json.loads(args.manifest.read_text(encoding="utf-8"))
    entries = set(ENTRY_TITLE_RE.findall(args.readme.read_text(encoding="utf-8")))
    seen: set[str] = set()
    problems: dict[str, list[str]] = {}

    for s in doc.get("files", []):
        errs = validate_record(s, entries, seen)
        if not errs and not args.offline:
            errs = verify_download(s, args.timeout)
        status = "FAIL" if errs else "ok"
        print(f"{status:4} {s.get('id', '?')}" + (f": {'; '.join(errs)}" if errs else ""))
        if errs:
            problems[s.get("id", "?")] = errs

    total = len(doc.get("files", []))
    print(f"\n{total - len(problems)}/{total} sample files passed" + (" (offline)" if args.offline else ""))

    if args.report:
        lines = [f"`scripts/check_samples.py` found **{len(problems)}** problem file(s) in `data/samples.json`:", ""]
        by_id = {s.get("id"): s for s in doc.get("files", [])}
        for sid, errs in problems.items():
            s = by_id.get(sid, {})
            lines.append(f"- **{sid}** ([origin]({s.get('url_landing', '')})): {'; '.join(errs)}")
        lines += ["", "Fix by re-pinning to a current commit and updating `bytes`/`sha256`, or by removing the file and the guides that use it."]
        args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
