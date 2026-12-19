#!/usr/bin/env python3
"""Detect and validate YAML flow sequences in Markdown bullet lines.

Example target line:  - [3, 4]
Validation uses PyYAML (yaml.safe_load) when available. If PyYAML is
not installed, a small fallback checker reports unbalanced brackets or
quotes and empty flow entries, so the tool still runs without it.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover - depends on environment
    yaml = None  # type: ignore


BULLET_FLOW_RE = re.compile(r"^\s*-\s+\[.*")


@dataclass
class Issue:
    path: str
    line: int
    message: str
    text: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.message}: {self.text.strip()}"


def _matching_close(text: str, start: int) -> int:
    """Return index of ']' matching '[' at start, respecting quotes, or -1."""
    depth = 0
    quote = None
    i = start
    while i < len(text):
        ch = text[i]
        if quote:
            if quote == '"' and ch == "\\" and i + 1 < len(text):
                i += 2
                continue
            if ch == quote:
                # '' is an escaped single quote in YAML
                if quote == "'" and i + 1 < len(text) and text[i + 1] == "'":
                    i += 2
                    continue
                quote = None
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def _fallback_error(text: str) -> str | None:
    start = text.find("[")
    if start < 0:
        return "no flow sequence found"
    end = _matching_close(text, start)
    if end < 0:
        return "unbalanced '[': missing closing ']' or unclosed quote"
    inner = text[start + 1:end].strip()
    if inner:
        # Empty entries such as [1,, 2] or [, 2] are invalid flow sequences.
        parts = []
        cur = ""
        quote = None
        for ch in inner:
            if quote:
                cur += ch
                if ch == quote:
                    quote = None
            elif ch in ("'", '"'):
                quote = ch
                cur += ch
            elif ch == ",":
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        parts.append(cur)
        if any(p.strip() == "" for p in parts):
            return "empty entry in flow sequence"
    tail = text[end + 1:].strip()
    if tail:
        return f"unexpected text after ']' : {tail!r}"
    return None


def validate_line(line: str) -> str | None:
    """Return an error message if the bullet flow line is invalid, else None."""
    candidate = line.strip()
    if yaml is not None:
        try:
            loaded = yaml.safe_load(candidate)
        except Exception as exc:  # yaml.YAMLError and subclasses
            first = str(exc).splitlines()[0] if str(exc) else exc.__class__.__name__
            return f"invalid YAML flow sequence ({first})"
        if not (isinstance(loaded, list) and len(loaded) == 1 and isinstance(loaded[0], list)):
            return "parsed YAML is not a single flow sequence"
        return None
    err = _fallback_error(candidate)
    return f"invalid YAML flow sequence ({err})" if err else None


def lint_text(text: str, path: str = "<text>") -> list[Issue]:
    issues: list[Issue] = []
    in_fence = False
    fence = ""
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            marker = stripped[:3]
            if not in_fence:
                in_fence, fence = True, marker
            elif marker == fence:
                in_fence = False
            continue
        if in_fence:
            continue
        if BULLET_FLOW_RE.match(line):
            err = validate_line(line)
            if err:
                issues.append(Issue(path, lineno, err, line))
    return issues


def lint_file(path: Path) -> list[Issue]:
    return lint_text(path.read_text(encoding="utf-8"), str(path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lint YAML flow sequences in Markdown bullet lines.")
    parser.add_argument("files", nargs="+", help="Markdown files to check")
    args = parser.parse_args(argv)
    issues: list[Issue] = []
    for name in args.files:
        p = Path(name)
        if not p.is_file():
            print(f"{name}: file not found", file=sys.stderr)
            return 2
        try:
            issues.extend(lint_file(p))
        except OSError as exc:
            print(f"{name}: {exc}", file=sys.stderr)
            return 2
    for issue in issues:
        print(issue)
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
