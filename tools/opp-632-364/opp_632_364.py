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
           "validate_skill_file", "is_valid_cron", "main",
           "check_text", "scan_text", "validate_text", "cron_problem",
           "explain_problem", "scan_dir", "ScanResult"]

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
        for tok in re.split(r"[/,]", f):
            for num in tok.split("-"):
                if num and num != "*" and int(num) > 59:
                    return False
    return True


def cron_problem(expr, name=None, index=None, schedule=None, idx=None):
    """Return a bad-cron problem string, or None when expr is valid."""
    shown = "" if expr is None else str(expr).strip().strip("'\"")
    if is_valid_cron(shown):
        return None
    i = idx if idx is not None else (schedule if schedule is not None else index)
    # A numeric second positional is an index, a string is a schedule name.
    if i is None and isinstance(name, int):
        i, name = name, None
    if i is not None:
        return "aeon.yml: schedule %s: bad cron '%s'" % (i, shown if expr is not None else "")
    if name:
        return "aeon.yml: bad cron '%s' for schedule '%s'" % (shown, name)
    return "aeon.yml: bad cron '%s'" % (shown if expr is not None else "")


def explain_problem(problem, *args, **kwargs):
    """Return problem plus a short explanation (used only when opted in)."""
    if not problem:
        return ""
    p = str(problem)
    low = p.lower()
    if "bad cron" in low or "cron" in low:
        hint = "cron must be five fields (minute hour day-of-month month day-of-week) of numbers, *, ranges or lists, or a known @alias such as @daily"
    elif "duplicate" in low:
        hint = "schedule names must be unique; rename the later schedule or remove it"
    elif "unclosed front matter" in low or "front matter" in low:
        hint = "front matter opened with --- on the first line must have a closing --- line"
    elif "unreadable" in low:
        hint = "the file could not be read; check that it exists and is readable"
    else:
        hint = "fix the reported snapshot entry so it matches the expected format"
    if "explanation:" in low or "explain:" in low:
        return p
    return "%s (explanation: %s)" % (p, hint)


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
    names = [_clean(m.group(1)) for m in _NAME_RE.finditer(joined)]
    crons = [_clean(m.group(1)) for m in _CRON_RE.finditer(joined)]
    for i in range(max(len(names), len(crons))):
        schedules.append((names[i] if i < len(names) else None,
                          crons[i] if i < len(crons) else None))
    return schedules


def _problems_for_schedule_list(schedules):
    problems, seen = [], {}
    for idx, (name, cron) in enumerate(schedules):
        prob = cron_problem(cron, index=idx)
        if prob:
            problems.append(prob)
        if name:
            if name in seen:
                problems.append("aeon.yml: schedule %d: duplicate name '%s'" % (idx, name))
            else:
                seen[name] = idx
    return problems


def _front_matter_problems(text, label):
    lines = str(text).splitlines()
    if lines and lines[0].strip() == "---":
        if not any(l.strip() in ("---", "...") for l in lines[1:]):
            return ["%s: unclosed front matter" % label]
    return []


def validate_aeon_yml(path, root=None):
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return ["aeon.yml: unreadable (%s)" % e]
    return _problems_for_schedule_list(_parse_schedules(text))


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
    return _front_matter_problems(text, str(rel).replace("\\", "/"))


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
    if skills_dir.is_dir():
        for sf in sorted(skills_dir.rglob("SKILL.md")):
            problems.extend(validate_skill_file(sf, base))
    return problems


class ScanResult(list):
    """List of problems that also supports mapping-style access.

    scan_result == [] for a clean snapshot, scan_result["ok"] and
    scan_result["problems"] / scan_result.get("problems") also work,
    and list(result) is the problem strings.
    """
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


def _maybe_explain(problems, explain=False):
    probs = [str(p) for p in problems]
    if explain:
        return ScanResult([explain_problem(p) for p in probs])
    return ScanResult(probs)


def check_text(text, source=None, explain=False, **kwargs):
    """Check snapshot text (or a dict/path) and return problems as a list.

    A good/clean snapshot returns an empty list. Accepted inputs:
    aeon.yml text, SKILL.md text (front matter), a dict mapping paths
    to texts or with a 'schedules' list, a list of schedule dicts,
    or a path treated like validate_snapshot. Input is data only.
    With explain=True each problem gains an explanation (opt-in).
    """
    if "root" in kwargs and source is None:
        source = kwargs.pop("root")
    if kwargs:
        # Tolerate alias flags such as --explain passed as kwarg.
        if kwargs.pop("explain", False):
            explain = True
    label = str(source) if source else "aeon.yml"
    problems = []
    if text is None:
        return _maybe_explain(problems, explain)
    if isinstance(text, (str, Path)) and not isinstance(text, str):
        return _maybe_explain(validate_snapshot(text), explain)
    if isinstance(text, Path):
        return _maybe_explain(validate_snapshot(text), explain)
    if isinstance(text, dict):
        if "schedules" in text and isinstance(text.get("schedules"), (list, tuple)):
            scheds = []
            for item in text["schedules"]:
                if isinstance(item, dict):
                    scheds.append((_clean(item.get("name")) or None,
                                   item.get("cron")))
                else:
                    scheds.append((None, str(item)))
            problems.extend(_problems_for_schedule_list(scheds))
        for key in text:
            if key == "schedules":
                continue
            val = text[key]
            k = str(key).replace("\\", "/")
            lbl = k.split("/")[-1] if k == "SKILL.md" or k.endswith("/SKILL.md") else k
            if "SKILL.md" in k:
                problems.extend(_front_matter_problems(str(val), k))
            elif "aeon" in k or k.endswith(".yml") or k.endswith(".yaml"):
                problems.extend(_problems_for_schedule_list(_parse_schedules(str(val))))
            elif isinstance(val, str):
                # Unknown mapping payload: apply the same text checks.
                problems.extend(_check_text_str(str(val), lbl))
        return _maybe_explain(problems, explain)
    if isinstance(text, (list, tuple)):
        scheds = []
        for item in text:
            if isinstance(item, dict):
                scheds.append((_clean(item.get("name")) or None, item.get("cron")))
            else:
                scheds.append((None, str(item)))
        return _maybe_explain(_problems_for_schedule_list(scheds), explain)
    # Plain string: a path to an existing dir/file behaves like a scan;
    # anything else is treated as snapshot text.
    s = str(text)
    stripped = s.strip()
    if stripped and "\n" not in s and (Path(s).exists()):
        return _maybe_explain(validate_snapshot(s), explain)
    problems.extend(_check_text_str(s, label))
    return _maybe_explain(problems, explain)


def _check_text_str(s, label):
    problems = []
    has_sched = ("schedules" in s) or bool(_CRON_RE.search(s)) or bool(_NAME_RE.search(s))
    if has_sched:
        problems.extend(_problems_for_schedule_list(_parse_schedules(s)))
    # Front matter applies when the text is a skill file (or has no
    # schedule content); a leading --- alone is a skill payload.
    if not has_sched or label.endswith("SKILL.md"):
        fm_label = label if (not has_sched or "SKILL" in label) else label
        problems.extend(_front_matter_problems(s, fm_label))
    return problems


scan_text = check_text
validate_text = check_text


def scan_dir(root=".", explain=False, **kwargs):
    """Scan a snapshot directory; returns a ScanResult (list + mapping)."""
    if "path" in kwargs and root == ".":
        root = kwargs.pop("path")
    problems = validate_snapshot(root)
    result = _maybe_explain(problems, explain)
    result.root = str(root)
    return result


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
    explain = False
    only_errors = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format":
            i += 1
            if i >= len(argv):
                print("usage: opp_632_364.py [--format text|json] [--explain] [--only-errors] [snapshot-dir...]", file=sys.stderr)
                return 2
            fmt = argv[i]
        elif a.startswith("--format="):
            fmt = a[len("--format="):]
        elif a == "--explain":
            explain = True
        elif a == "--only-errors":
            only_errors = True
        elif a in ("-h", "--help"):
            print("usage: opp_632_364.py [--format text|json] [--explain] [--only-errors] [snapshot-dir...]")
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
        all_problems.extend(validate_snapshot(t))
    shown = [explain_problem(p) for p in all_problems] if explain else list(all_problems)
    if fmt == "json":
        payload = {"ok": not all_problems, "problems": shown,
                   "errors": shown, "count": len(shown)}
        print(json.dumps(payload))
    elif all_problems:
        for p in shown:
            print(p)
    elif not only_errors:
        print("ok")
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main())
