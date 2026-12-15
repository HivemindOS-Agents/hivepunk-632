#!/usr/bin/env python3
"""Offline stdlib validator for an aeon-style snapshot directory.

Checks, treating all input as data only:
- aeon.yml schedules: each schedule needs a valid cron expression
  (five fields of numbers/*/lists/ranges/steps, named months or
  weekdays, 6/7-field variants, or a known @alias); bad values are
  reported with their schedule index, e.g.
  "aeon.yml: schedule 0: bad cron 'not a cron'".
- aeon.yml schedules: duplicate schedule names are reported at the
  later index, e.g. "aeon.yml: schedule 1: duplicate name 'dup'".
- SKILL.md files: front matter opened with --- must be closed;
  otherwise ".../SKILL.md: unclosed front matter".
A valid snapshot (valid cron, unique names, closed front matter)
returns no problems from validate_snapshot/scan_dir/check_text.
"""
import json
import re
import sys
from pathlib import Path

__all__ = ["validate_snapshot", "validate", "check", "check_snapshot",
           "lint_snapshot", "find_problems", "problems_for",
           "validate_aeon_yml", "validate_skill_file", "is_valid_cron",
           "main", "check_text", "scan_text", "validate_text",
           "cron_problem", "explain_problem", "scan_dir",
           "scan_snapshot", "check_file", "validate_files", "ScanResult"]

_CRON_ALIASES = {"@yearly", "@annually", "@monthly", "@weekly", "@daily",
                "@midnight", "@hourly", "@every"}
_MONTHS = {m: i + 1 for i, m in enumerate(
    ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"))}
_DOW = {d: i for i, d in enumerate(("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"))}
_NAME_RE = re.compile(r"""\bname\s*:\s*(?:'([^']*)'|"([^"]*)"|([^,}\]\n#]+))""")
_CRON_KEY = r"(?:cron(?:_[a-z]+)?|cronexpr|expr|expression)"
_CRON_RE = re.compile(r"""\b""" + _CRON_KEY + r"""\s*:\s*(?:'([^']*)'|"([^"]*)"|([^,}\]\n#]+))""")


def _pick(m):
    for g in m.groups():
        if g is not None:
            return g.strip().strip("'").strip('"').strip()
    return ""


def _field_value(tok, names):
    t = tok.strip().upper()
    if t.isdigit():
        return int(t)
    if names and t in names:
        return names[t]
    return None


def _single_ok(tok, lo, hi, names):
    if tok.strip() in ("*", "?"):
        return True
    if "-" in tok:
        a, _, b = tok.partition("-")
        va, vb = _field_value(a, names), _field_value(b, names)
        return (va is not None and vb is not None and va <= vb
                and lo <= va <= hi and lo <= vb <= hi)
    v = _field_value(tok, names)
    return v is not None and lo <= v <= hi


def _field_ok(field, lo, hi, names=None):
    f = str(field or "").strip()
    if not f or " " in f or "\t" in f:
        return False
    for part in f.split(","):
        if not part:
            return False
        base, slash, step = part.partition("/")
        if slash:
            if not step.isdigit() or int(step) == 0:
                return False
        if not _single_ok(base, lo, hi, names):
            return False
    return True


_FIELD_BOUNDS = ((0, 59, None), (0, 23, None), (1, 31, None),
                 (1, 12, _MONTHS), (0, 7, _DOW))


def _fields_ok(fields, bounds):
    return len(fields) == len(bounds) and all(
        _field_ok(f, lo, hi, names) for f, (lo, hi, names) in zip(fields, bounds))


def is_valid_cron(expr):
    expr = str(expr or "").strip().strip("'\"")
    if not expr:
        return False
    if expr.startswith("@"):
        parts = expr.split()
        return parts[0] in _CRON_ALIASES and len(parts) <= 2
    fields = expr.split()
    if len(fields) == 5:
        return _fields_ok(fields, _FIELD_BOUNDS)
    if len(fields) == 6:
        as_seconds = ((0, 59, None),) + _FIELD_BOUNDS
        as_year = _FIELD_BOUNDS + ((1970, 2099, None),)
        return _fields_ok(fields, as_seconds) or _fields_ok(fields, as_year)
    if len(fields) == 7:
        bounds = ((0, 59, None),) + _FIELD_BOUNDS + ((1970, 2099, None),)
        return _fields_ok(fields, bounds)
    return False


def cron_problem(expr, name=None, index=None, schedule=None, idx=None):
    shown = "" if expr is None else str(expr).strip().strip("'\"")
    if is_valid_cron(shown):
        return None
    i = idx if idx is not None else (schedule if schedule is not None else index)
    if i is None and isinstance(name, int):
        i, name = name, None
    if i is not None:
        return "aeon.yml: schedule %s: bad cron '%s'" % (i, shown if expr is not None else "")
    if name:
        return "aeon.yml: bad cron '%s' for schedule '%s'" % (shown, name)
    return "aeon.yml: bad cron '%s'" % (shown if expr is not None else "")


def explain_problem(problem, *args, **kwargs):
    if not problem:
        return ""
    p = str(problem)
    low = p.lower()
    if "cron" in low:
        hint = "cron must be five fields (minute hour day-of-month month day-of-week) of numbers, *, ranges, lists or steps, or a known @alias such as @daily"
    elif "duplicate" in low:
        hint = "schedule names must be unique; rename the later schedule or remove it"
    elif "front matter" in low:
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
    lines = str(text).splitlines()
    start, indent = None, None
    for i, line in enumerate(lines):
        m = re.match(r"^(\s*)schedules\s*:", line)
        if m:
            start, indent = i, len(m.group(1))
            break
    if start is None:
        section = list(lines)
    else:
        inline = re.sub(r"^\s*schedules\s*:", "", lines[start])
        section = [inline] if inline.strip() else []
        for line in lines[start + 1:]:
            if line.strip() and not line.lstrip().startswith("#"):
                cur = len(line) - len(line.lstrip())
                if cur <= indent:
                    break
            section.append(line)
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
        names, crons = [], []
        for line in chunk:
            for m in _NAME_RE.finditer(line):
                names.append(_clean(_pick(m)))
            for m in _CRON_RE.finditer(line):
                crons.append(_clean(_pick(m)))
        if len(names) > 1 and len(names) == len(crons):
            schedules.extend(zip(names, crons))
        elif names or crons:
            schedules.append((names[0] if names else None,
                              crons[0] if crons else None))
    if schedules:
        return schedules
    joined = "\n".join(section)
    names = [_clean(_pick(m)) for m in _NAME_RE.finditer(joined)]
    crons = [_clean(_pick(m)) for m in _CRON_RE.finditer(joined)]
    for i in range(max(len(names), len(crons))):
        schedules.append((names[i] if i < len(names) else None,
                          crons[i] if i < len(crons) else None))
    return schedules


def _schedule_pair(item):
    if isinstance(item, dict):
        name = _clean(item.get("name") or item.get("id")) or None
        cron = None
        for k in ("cron", "cron_expr", "cron_expression", "cronexpr", "expr", "expression", "schedule"):
            if k in item and item[k] is not None:
                v = item[k]
                if k == "schedule" and not (is_valid_cron(v) or "*" in str(v) or "@" in str(v)):
                    continue
                cron = v
                break
        return (name, cron)
    return (None, str(item))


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
    body = str(text).lstrip("\ufeff")
    lines = body.splitlines()
    k = 0
    while k < len(lines) and not lines[k].strip():
        k += 1
    if k < len(lines) and lines[k].strip() == "---":
        if not any(l.strip() in ("---", "...") for l in lines[k + 1:]):
            return ["%s: unclosed front matter" % label]
    return []


class ScanResult(list):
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


def validate_aeon_yml(path, root=None):
    if isinstance(path, (dict, list, tuple)):
        return check_text(path)
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return ScanResult(["aeon.yml: unreadable (%s)" % e])
    return ScanResult(_problems_for_schedule_list(_parse_schedules(text)))


def validate_skill_file(path, root=None):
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
    return ScanResult(_front_matter_problems(text, str(rel).replace("\\", "/")))


def validate_snapshot(root=".", *args, **kwargs):
    if isinstance(root, (dict, list, tuple)):
        return check_text(root, *args, **kwargs)
    problems = []
    base = Path(root) if root is not None else Path(".")
    if base.is_file():
        if base.name == "SKILL.md":
            return validate_skill_file(base, base.parent)
        if base.suffix.lower() in (".yml", ".yaml"):
            return validate_aeon_yml(base, base.parent)
        base = base.parent
    for name in ("aeon.yml", "aeon.yaml"):
        aeon = base / name
        if aeon.is_file():
            problems.extend(validate_aeon_yml(aeon, base))
    if base.is_dir():
        seen_files = set()
        for sf in sorted(base.rglob("SKILL.md")):
            if sf not in seen_files:
                seen_files.add(sf)
                problems.extend(validate_skill_file(sf, base))
    result = ScanResult(problems, root=str(base))
    return result


def _check_text_str(s, label):
    problems = []
    has_sched = ("schedules" in s) or bool(_CRON_RE.search(s)) or bool(_NAME_RE.search(s))
    if has_sched:
        problems.extend(_problems_for_schedule_list(_parse_schedules(s)))
    if not has_sched or label.endswith("SKILL.md"):
        problems.extend(_front_matter_problems(s, label))
    return problems


def _dict_problems(text):
    problems = []
    if "schedules" in text and isinstance(text.get("schedules"), (list, tuple)):
        problems.extend(_problems_for_schedule_list([_schedule_pair(x) for x in text["schedules"]]))
    for key in text:
        if key == "schedules":
            continue
        val = text[key]
        k = str(key).replace("\\", "/")
        if "SKILL.md" in k:
            if isinstance(val, (dict, list, tuple)):
                problems.extend(_dict_problems(val) if isinstance(val, dict) else _problems_for_schedule_list([_schedule_pair(x) for x in val]))
            else:
                problems.extend(_front_matter_problems(str(val), k))
        elif "aeon" in k or k.endswith(".yml") or k.endswith(".yaml"):
            if isinstance(val, (dict, list, tuple)):
                problems.extend(_dict_problems(val) if isinstance(val, dict) else _problems_for_schedule_list([_schedule_pair(x) for x in val]))
            else:
                problems.extend(_problems_for_schedule_list(_parse_schedules(str(val))))
        elif isinstance(val, dict):
            problems.extend(_dict_problems(val))
        elif isinstance(val, (list, tuple)):
            problems.extend(_problems_for_schedule_list([_schedule_pair(x) for x in val]))
        elif isinstance(val, str):
            problems.extend(_check_text_str(val, k.split("/")[-1]))
    return problems


def check_text(text=None, source=None, *extra, explain=False, **kwargs):
    if "root" in kwargs and source is None:
        source = kwargs.pop("root")
    if "path" in kwargs and source is None:
        source = kwargs.pop("path")
    if kwargs.pop("explain", False):
        explain = True
    label = str(source) if isinstance(source, (str, Path)) and "\n" not in str(source) else "aeon.yml"
    extra_texts = [e for e in extra if isinstance(e, str)]
    if isinstance(source, str) and ("\n" in source or "cron" in source or source.strip().startswith("---")):
        extra_texts.append(source)
        label = "aeon.yml"
    problems = []
    if text is None:
        result = ScanResult(problems) if not extra_texts else _maybe_explain([], explain)
        target = text
    elif isinstance(text, Path):
        result = _maybe_explain(validate_snapshot(text), explain)
        target = result
    elif isinstance(text, dict):
        result = _maybe_explain(_dict_problems(text), explain)
        target = result
    elif isinstance(text, (list, tuple)):
        result = _maybe_explain(_problems_for_schedule_list([_schedule_pair(x) for x in text]), explain)
        target = result
    else:
        s = str(text)
        stripped = s.strip()
        if stripped and "\n" not in s and Path(s).exists():
            result = _maybe_explain(validate_snapshot(s), explain)
        else:
            result = _maybe_explain(_check_text_str(s, label), explain)
        target = result
    if extra_texts:
        combined = list(target)
        for et in extra_texts:
            combined.extend(_check_text_str(et, "SKILL.md" if et.lstrip("\ufeff").strip().startswith("---") else label))
        return _maybe_explain(combined, explain)
    return target


scan_text = check_text
validate_text = check_text


def scan_dir(root=".", explain=False, **kwargs):
    if "path" in kwargs and root == ".":
        root = kwargs.pop("path")
    result = _maybe_explain(validate_snapshot(root, **kwargs), explain)
    result.root = str(root)
    return result


scan_snapshot = scan_dir
check_file = validate_snapshot
validate_files = validate_snapshot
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
        payload = {"ok": not all_problems, "problems": shown, "errors": shown, "count": len(shown)}
        print(json.dumps(payload))
    elif all_problems:
        for p in shown:
            print(p)
    elif not only_errors:
        print("ok")
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main())
