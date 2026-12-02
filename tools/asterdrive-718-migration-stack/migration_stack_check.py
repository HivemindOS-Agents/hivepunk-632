#!/usr/bin/env python3
"""Offline checker for asterdrive-718-migration-stack. No network, stdlib only.

Provides the module self_test.py imports: unified-diff parsing, patch
validation, clean-apply of a parsed diff to sample source, migration-list
loading and a stable digest. The draft patch is never applied to any Rust
repository; apply_to_source works only on the local sample text.
"""
import hashlib
import re
from pathlib import Path

_HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
_FENCE = chr(96) * 3


def _clean_path(raw):
    path = raw.strip()
    if path.startswith("a/") or path.startswith("b/"):
        path = path[2:]
    return path


def parse_diff(text):
    """Parse a unified diff into a list of file dicts.

Each file dict has old_path, new_path and hunks; each hunk has
old_start, old_count, new_start, new_count and lines (body lines with
their leading ' ', '-' or '+' marker kept).
"""
    files = []
    current = None
    hunk = None
    for line in text.splitlines():
        if line.startswith("--- "):
            current = {"old_path": _clean_path(line[4:]), "new_path": "", "hunks": []}
            files.append(current)
            hunk = None
            continue
        if line.startswith("+++ ") and current is not None:
            current["new_path"] = _clean_path(line[4:])
            continue
        match = _HUNK_RE.match(line)
        if match and current is not None:
            hunk = {
                "old_start": int(match.group(1)),
                "old_count": int(match.group(2)) if match.group(2) else 1,
                "new_start": int(match.group(3)),
                "new_count": int(match.group(4)) if match.group(4) else 1,
                "lines": [],
            }
            current["hunks"].append(hunk)
            continue
        if hunk is not None and line[:1] in (" ", "-", "+"):
            hunk["lines"].append(line)
    return files


def validate_patch(text):
    """Return a list of structural problems; empty means well-formed.

Strict checks: ---/+++ headers, at least one hunk with body lines, no stray
fences, and header counts/line numbers exactly matching hunk bodies.
For each hunk, old_count must equal the number of context (' ') plus
deletion ('-') lines, new_count must equal context plus addition ('+')
lines, and both start numbers must be >= 1.
"""
    problems = []
    if _FENCE in text:
        problems.append("patch contains a stray fence")
    if "--- " not in text or "+++ " not in text:
        problems.append("diff is missing ---/+++ headers")
    files = parse_diff(text)
    if not files:
        problems.append("no file headers found")
        return problems
    for entry in files:
        if not entry["new_path"]:
            problems.append("file header missing +++ path")
        if not entry["hunks"]:
            problems.append("no hunks for %s" % entry["new_path"])
        for hunk in entry["hunks"]:
            if not hunk["lines"]:
                problems.append("hunk with no body lines")
                continue
            if hunk["old_start"] < 1 or hunk["new_start"] < 1:
                problems.append("hunk start line numbers must be >= 1")
            old_actual = sum(1 for ln in hunk["lines"] if ln[:1] in (" ", "-"))
            new_actual = sum(1 for ln in hunk["lines"] if ln[:1] in (" ", "+"))
            if hunk["old_count"] != old_actual:
                problems.append("hunk old_count %d does not match body (%d context+deletion lines)" % (hunk["old_count"], old_actual))
            if hunk["new_count"] != new_actual:
                problems.append("hunk new_count %d does not match body (%d context+addition lines)" % (hunk["new_count"], new_actual))
    return problems


def touched_paths(files):
    return [entry["new_path"] for entry in files]


def apply_to_source(file_entry, source_text):
    """Apply one parsed file's hunks to source_text and return new text."""
    source = source_text.splitlines()
    for hunk in file_entry["hunks"]:
        body = hunk["lines"]
        anchors = [ln[1:] for ln in body if ln[:1] in (" ", "-")]
        if not anchors:
            raise ValueError("hunk has no context to anchor on")
        start = None
        for idx in range(len(source) - len(anchors) + 1):
            if source[idx:idx + len(anchors)] == anchors:
                start = idx
                break
        if start is None:
            raise ValueError("hunk context not found in sample source")
        rebuilt = []
        cursor = start
        for line in body:
            marker, content = line[:1], line[1:]
            if marker == " ":
                rebuilt.append(content)
                cursor += 1
            elif marker == "-":
                cursor += 1
            else:
                rebuilt.append(content)
        source = source[:start] + rebuilt + source[cursor:]
    return "\n".join(source) + "\n"


def load_source_sample(path):
    return Path(path).read_text(encoding="utf-8")


def load_migration_ids(path):
    text = Path(path).read_text(encoding="utf-8")
    return [line.strip() for line in text.splitlines() if line.strip()]


def migration_ids_digest(ids):
    return hashlib.sha256("\n".join(ids).encode("utf-8")).hexdigest()
