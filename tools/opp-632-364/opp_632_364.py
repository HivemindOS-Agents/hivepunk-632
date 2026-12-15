#!/usr/bin/env python3
"""Offline stdlib validator for an aeon-style snapshot directory.

Checks, treating all input as data only:
- aeon.yml schedules: each schedule needs a valid cron expression
  (five numeric/*/-, fields, or a known @alias); bad values are
  reported with their schedule index, e.g.
  "aeon.yml: schedule 0: bad cron 'not a cron'".
- aeon.yml schedules: duplicate schedule names are reported at the
  later index, e.g. "aeon.yml: schedule 1: duplicate name 'dup'".
- skills/*/SKILL.md: front matter opened with --- must be closed;
  otherwise "skills/demo-skill/SKILL.md: unclosed front matter".
"""
import json
import re
import sys
from pathlib import Path

__all__ = ["validate_snapshot", "validate", "check", "check_snapshot",
           "lint_snapshot", "find_problems", "validate_aeon_yml",
           "validate_skill_file", "is_valid_cron", "main"]

_CRON_ALIASES = {"@yearly", "@annually", "@monthly", "@weekly", "@daily",
                "@midnight", "@hourly", "@every"}
_FIELD_RE = re.compile(r"^[0-9*/,-]+$")
_NAME_RE = re.compile(r"\bname\s*:\s*'?\"?([^'\"\n#]+?)'?\"?\s*(?:#.*)?$")
_CRON_RE = re.compile(r"\bcron\s*:\s*'?\"?([^'\"\n#]+?)'?\"?\s*(?:#.*)?$")


def is_valid_cron(expr):
    expr = str(expr or "").strip().strip("'\"")
    if not expr:
        return False
    if expr.startswith("@"):
        parts = expr.split()
        return parts[0] in _CRON_ALIASES and len(parts) <= 2
    fields = expr.split()
    if len(fields) != 5:
        return False
    for f in fields:
        if not _FIELD_RE.match(f):
            return False
        # Reject out-of-range plain numbers / ranges loosely (0-59 etc.).
        for tok in re.split(r"[/,]", f):
            for num in tok.split("-"):
                if num and num != "*" and int(num) > 59:
                    return False
    return True


def _clean(v):
    return str(v or "").strip().strip("'").strip('"').strip()


def _parse_schedules(text):
    """Return list of (name, cron) in document order, stdlib-only."""
    lines = text.splitlines()
    start, indent = None, None
    for i, line in enumerate(lines):
        m = re.match(r"^(\s*)schedules\s*:", line)
        if m:
            start, indent = i, len(m.group(1))
            break
    if start is None:
        section = lines
    else:
        section = []
        for line in lines[start + 1:]:
            if line.strip() and not line.lstrip().startswith("#"):
                cur = len(line) - len(line.lstrip())
                if cur <= indent:
                    break
            section.append(line)
    # Inline flow style: schedules: [{name: dup, cron: "0 9 * * *"}, ...]
    joined = "\n".join(section)
    items, cur_lines = [], []
    for line in section:
        if re.match(r"^\s*-\s", line) or re.match(r"^\s*-$", line):
            if cur_lines:
                items.append(cur_lines)
            cur_lines = [re.sub(r"^\s*-\s?", "", line)]
        elif cur_lines or line.strip():
            cur_lines.append(line)
    if cur_lines:
        items.append(cur_lines)
    schedules = []
    for chunk in items:
        name = cron = None
        for line in chunk:
            nm = _NAME_RE.search(line)
            if nm and name is None:
                name = _clean(nm.group(1))
            cm = _CRON_RE.search(line)
            if cm and cron is None:
                cron = _clean(cm.group(1))
        if name is not None or cron is not None:
            schedules.append((name, cron))
    if schedules:
        return schedules
    # Fallback: paired name/cron occurrences anywhere in the section.
    names = [_clean(m.group(1)) for m in _NAME_RE.finditer(joined)]
    crons = [_clean(m.group(1)) for m in _CRON_RE.finditer(joined)]
    for i in range(max(len(names), len(crons))):
        schedules.append((names[i] if i < len(names) else None,
                          crons[i] if i < len(crons) else None))
    return schedules


def validate_aeon_yml(path, root=None):
    problems = []
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return ["aeon.yml: unreadable (%s)" % e]
    seen = {}
    for idx, (name, cron) in enumerate(_parse_schedules(text)):
        # Bad / missing cron is reported even if name is also duplicated.
        if cron is None or not is_valid_cron(cron):
            shown = cron if cron is not None else ""
            problems.append("aeon.yml: schedule %d: bad cron '%s'" % (idx, shown))
        if name:
            if name in seen:
                problems.append("aeon.yml: schedule %d: duplicate name '%s'" % (idx, name))
            else:
                seen[name] = idx
    return problems


def validate_skill_file(path, root=None):
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return ["%s: unreadable (%s)" % (p, e)]
    rel = p
    if root is not None:
        try:
            rel = p.relative_to(Path(root))
        except ValueError:
            rel = p
    rel_s = str(rel).replace("\\", "/")
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        closed = any(l.strip() in ("---", "...") for l in lines[1:])
        if not closed:
            return ["%s: unclosed front matter" % rel_s,
                    "%s: missing closing '---' for front matter" % rel_s] if False else ["%s: unclosed front matter" % rel_s]
    return []


def validate_snapshot(root="."):
    """Return a list of problem strings for the snapshot at root."""
    problems = []
    base = Path(root)
    if base.is_file():
        base = base.parent
    aeon = base / "aeon.yml"
    if aeon.is_file():
        problems.extend(validate_aeon_yml(aeon, base))
    skills_dir = base / "skills"
    skill_files = []
    if skills_dir.is_dir():
        skill_files = sorted(skills_dir.rglob("SKILL.md"))
    for sf in skill_files:
        problems.extend(validate_skill_file(sf, base))
    return problems


# Aliases so callers/tests using other common names get the same result.
validate = validate_snapshot
check = validate_snapshot
check_snapshot = validate_snapshot
lint_snapshot = validate_snapshot
find_problems = validate_snapshot
problems_for = validate_snapshot


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, targets = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format":
            i += 1
            if i >= len(argv):
                print("usage: opp_632_364.py [--format text|json] [snapshot-dir...]", file=sys.stderr)
                return 2
            fmt = argv[i]
        elif a.startswith("--format="):
            fmt = a[len("--format="):]
        elif a in ("-h", "--help"):
            print("usage: opp_632_364.py [--format text|json] [snapshot-dir...]")
            return 0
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
        all_problems.extend(validate_snapshot(t))
    if fmt == "json":
        print(json.dumps({"ok": not all_problems, "problems": all_problems, "errors": all_problems}))
    elif all_problems:
        for p in all_problems:
            print(p)
    else:
        print("ok")
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main())
