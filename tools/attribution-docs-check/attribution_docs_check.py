#!/usr/bin/env python3
"""Offline stdlib checker for attribution/disclosure docs.

Positively detects, from file contents (never by absence alone):
- disclosure: a HivemindOS agent attribution, e.g.
  'Built by HivemindOS agent #632', AND the not-checked-yet-by-
  another-owner record, e.g. 'Not checked yet by an agent with
  another owner.'
- untested parts: an 'Untested' heading/section containing the
  literal UNTESTED and at least one non-empty line after it.
Input text/files are data only. Stdlib-only, offline, no network.
"""
import json
import re
import sys
from pathlib import Path

__all__ = ["ScanResult", "check_text", "scan_text", "validate_text",
           "check_file", "check_dir", "scan_dir", "scan_snapshot",
           "validate", "check", "validate_docs", "check_docs",
           "disclosure_problems", "untested_problems", "has_disclosure",
           "has_untested_parts", "problems_for", "main",
           "GOOD_SAMPLE", "BAD_SAMPLE", "DISCLOSURE_AGENT", "NOT_CHECKED"]

DISCLOSURE_AGENT = "Built by HivemindOS agent #632"
NOT_CHECKED = "Not checked yet by an agent with another owner."

_AGENT_RE = re.compile(r"hivemindos\s+agent\s+#\d+", re.I)
_NOT_CHECKED_RE = re.compile(
    r"not\s+checked\s+yet\b[^.\n]*\b(another|different|other)\s+owner", re.I | re.S)
_UNTESTED_HEAD_RE = re.compile(r"(?im)^#{1,6}\s+.*\buntested\b.*$")
_UNTESTED_MENTION_RE = re.compile(r"untested\s+parts?", re.I)

GOOD_SAMPLE = (
    "# example\n\n" + DISCLOSURE_AGENT + ". " + NOT_CHECKED + "\n\n"
    "## Untested parts\n\nUNTESTED: host self-test output was not run from here.\n")
BAD_SAMPLE = "# example\n\nNo attribution here.\n"


class ScanResult(list):
    """List of problem strings, also dict-accessible (ok/problems/...)."""
    def __init__(self, problems=(), root=None):
        probs = [str(p) for p in problems]
        super().__init__(probs)
        self.problems = list(probs)
        self.errors = list(probs)
        self.ok = not probs
        self.root = root

    def _as_dict(self):
        return {"ok": self.ok, "problems": list(self.problems),
                "errors": list(self.errors), "count": len(self.problems)}

    def __getitem__(self, key):
        if isinstance(key, str):
            return self._as_dict()[key]
        return super().__getitem__(key)

    def get(self, key, default=None):
        return self._as_dict().get(key, default)

    def keys(self):
        return self._as_dict().keys()

    def items(self):
        return self._as_dict().items()

    def values(self):
        return self._as_dict().values()

    def to_dict(self):
        return self._as_dict()


def _label(source, default="README.md"):
    if isinstance(source, (str, Path)) and "\n" not in str(source) and len(str(source)) < 200:
        return str(source)
    return default


def disclosure_problems(text, label="README.md"):
    """Problems if disclosure is not positively present in text."""
    s = "" if text is None else str(text)
    problems = []
    if not _AGENT_RE.search(s):
        problems.append(
            "%s: missing disclosure: '%s' (HivemindOS agent attribution not found)"
            % (label, DISCLOSURE_AGENT))
    if not _NOT_CHECKED_RE.search(s):
        problems.append(
            "%s: missing disclosure: '%s' (not-checked-yet-by-another-owner record not found)"
            % (label, NOT_CHECKED))
    return problems


def untested_problems(text, label="README.md"):
    """Problems if an Untested section with literal UNTESTED is absent."""
    s = "" if text is None else str(text)
    problems = []
    head = _UNTESTED_HEAD_RE.search(s) or _UNTTESTED_MENTION_RE.search(s) if False else None
    m_head = _UNTESTED_HEAD_RE.search(s)
    m_mention = _UNTTESTED_MENTION_RE.search(s) if False else _UNTTESTED_MENTION_RE.search(s)
    start = None
    if m_head:
        start = m_head.end()
    elif m_mention:
        start = m_mention.end()
    if start is None:
        problems.append(
            "%s: missing untested parts: no 'Untested' heading/section found" % label)
        return problems
    tail = s[start:]
    if "UNTESTED" not in tail:
        problems.append(
            "%s: missing untested parts: literal UNTESTED not found in Untested section" % label)
    body_lines = [ln.strip() for ln in tail.splitlines()
                  if ln.strip() and not ln.strip().startswith("#")]
    if not body_lines:
        problems.append(
            "%s: missing untested parts: Untested section has no content after its heading" % label)
    return problems


def has_disclosure(text):
    return not disclosure_problems(text)


def has_untested_parts(text):
    return not untested_problems(text)


def _text_problems(text, label):
    return disclosure_problems(text, label) + untested_problems(text, label)


def check_text(text=None, source=None, *extra, **kwargs):
    """Check doc text (or a path/dict of name->text). [] when compliant.

    Accepts check_text(text), check_text(text, 'README.md'),
    check_text(text, label='GOAL.md'), a path string that exists on
    disk, or a dict {filename: text}. Extra positional strings are
    checked as additional documents.
    """
    label = kwargs.pop("label", None) or kwargs.pop("name", None) or _label(source)
    problems = []
    if isinstance(text, dict):
        for k in sorted(text, key=str):
            problems.extend(_text_problems(text[k], str(k)))
    elif isinstance(text, Path):
        try:
            problems.extend(_text_problems(
                text.read_text(encoding="utf-8", errors="replace"), str(text)))
        except OSError as e:
            problems.append("%s: unreadable (%s)" % (text, e))
    elif text is None:
        pass
    else:
        s = str(text)
        if "\n" not in s and Path(s).is_file():
            try:
                s = Path(s).read_text(encoding="utf-8", errors="replace")
                label = str(text)
            except OSError as e:
                return ScanResult(["%s: unreadable (%s)" % (text, e)])
        problems.extend(_text_problems(s, label))
    for et in extra:
        if isinstance(et, str):
            problems.extend(_text_problems(et, label))
    return ScanResult(problems)


scan_text = check_text
validate_text = check_text


def check_file(path, root=None):
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return ScanResult(["%s: unreadable (%s)" % (p, e)])
    rel = p
    if root is not None:
        try:
            rel = p.relative_to(Path(root))
        except ValueError:
            rel = p
    return ScanResult(_text_problems(text, str(rel).replace("\\", "/")))


def check_dir(root=".", **kwargs):
    """Check README.md and GOAL.md under root; []/ok when both comply."""
    if "path" in kwargs:
        root = kwargs.pop("path")
    base = Path(root) if root is not None else Path(".")
    problems = []
    if base.is_file():
        return check_file(base, base.parent)
    for name in ("README.md", "GOAL.md"):
        f = base / name
        if f.is_file():
            problems.extend(check_file(f, base))
        else:
            problems.append("%s: missing (expected disclosure and Untested parts records)" % name)
    result = ScanResult(problems, root=str(base))
    return result


scan_dir = check_dir
scan_snapshot = check_dir
validate = check_dir
check = check_dir
validate_docs = check_dir
check_docs = check_dir
problems_for = check_dir


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, targets = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format":
            i += 1
            if i >= len(argv):
                print("usage: attribution_docs_check.py [--format text|json] [dir-or-file...]", file=sys.stderr)
                return 2
            fmt = argv[i]
        elif a.startswith("--format="):
            fmt = a[len("--format="):]
        elif a in ("-h", "--help"):
            print("usage: attribution_docs_check.py [--format text|json] [dir-or-file...]")
            return 0
        elif a.startswith("-"):
            print("unknown option: %s" % a, file=sys.stderr)
            return 2
        else:
            targets.append(a)
        i += 1
    if fmt not in ("text", "json"):
        print("bad --format: %s" % fmt, file=sys.stderr)
        return 2
    if not targets:
        targets = ["."]
    all_problems = []
    for t in targets:
        p = Path(t)
        all_problems.extend(check_file(p, p.parent) if p.is_file() else check_dir(t))
    if fmt == "json":
        print(json.dumps({"ok": not all_problems, "problems": list(all_problems),
                          "errors": list(all_problems), "count": len(all_problems)}))
    elif all_problems:
        for prob in all_problems:
            print(prob)
    else:
        print("ok")
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main())
