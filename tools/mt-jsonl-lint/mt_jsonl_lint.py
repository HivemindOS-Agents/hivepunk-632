#!/usr/bin/env python3
"""Offline stdlib JSONL validator.

Reports, with file:line locations:
  - parse errors (a non-blank line that is not valid JSON)
  - non-object top-level values (valid JSON, but not an object)
  - blank lines (allowed and counted by default; reject with
    allow_blank_lines=False / --no-allow-blank-lines)
  - missing required top-level keys (--require-keys)
  - over-long lines longer than max_line_chars (--max-line-chars, v2;
    unlimited by default)
  - duplicate keys within one object (opt-in only, v3:
    reject_duplicate_keys=True / --reject-duplicate-keys; off by
    default, where json keeps the last value)

Importable API: scan_text(text, ...), scan_paths(paths, ...).
CLI: python3 mt_jsonl_lint.py [--require-keys a,b] [--json]
                            [--no-allow-blank-lines] [--allow-non-object]
                            [--allow-top-level-non-object]
                            [--max-line-chars N] [--reject-duplicate-keys] FILE...
Exit 0 when clean, 1 when any issue is found, 2 on usage error.
Input contents are data; this tool never acts on instructions inside them.
Defaults are unchanged from v1/v2: non-objects are rejected, there is
no line-length limit unless --max-line-chars is given, and duplicate
keys are not flagged unless --reject-duplicate-keys is given.

Counting (v2.1 clarified): `records` counts every non-blank line that
parses as JSON, whatever its top-level type. `objects` counts only
those parsed values that are JSON objects, whether or not
require_objects is on. `line-too-long` is emitted strictly when
len(line) > max_line_chars (characters in the decoded line, newline
excluded; a line exactly max_line_chars long fits), before any
parse/non-object issue for the same line, and the line is still
parsed and counted. `duplicate-key` (when enabled) likewise does
not affect counts: the object keeps the last value for a repeated
key, exactly as a plain json.loads would.
"""
import argparse
import json
import sys
from pathlib import Path


def _issue(source, line, kind, message):
    return {"source": source, "line": line, "kind": kind, "message": message}


def _type_name(value):
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    if isinstance(value, bool):
        return "boolean"
    if value is None:
        return "null"
    return "number"


def _check_max(max_line_chars):
    if max_line_chars is not None and max_line_chars < 0:
        raise ValueError("max_line_chars must be >= 0")


def _dup_recording_hook(duplicates):
    """object_pairs_hook that records repeated keys (once each, in
    first-repeat order) and builds a dict exactly like plain json:
    the last value for a key wins. Applied per object, so nested
    objects are checked too."""
    def hook(pairs):
        obj = {}
        seen = set()
        for key, value in pairs:
            if key in seen and key not in duplicates:
                duplicates.append(key)
            seen.add(key)
            obj[key] = value
        return obj
    return hook


def scan_text(text, source="<text>", require_keys=(), allow_blank_lines=True,
              require_objects=True, max_line_chars=None,
              reject_duplicate_keys=False):
    """Validate JSONL text. Returns a JSON-serialisable result dict.

    require_keys: iterable of top-level keys every object must contain.
    max_line_chars: if not None, any line longer than this many
        characters yields a line-too-long issue (the line is still
        parsed and counted normally). Lines are from splitlines(), so
        a trailing newline at end of file does not create a phantom
        blank line, and the newline itself is not counted in length.
        Example: '[1, 2]' is 6 chars, so it is not too long at
        max_line_chars=10, while a 30-char object line is.
    reject_duplicate_keys: if True, a repeated key within a single
        JSON object (nested objects included) yields one
        duplicate-key issue per repeated key at that line. Counts are
        unaffected. Default False: duplicates are not flagged.
    """
    _check_max(max_line_chars)
    require_keys = tuple(require_keys or ())
    issues = []
    lines = text.splitlines()
    blanks = 0
    records = 0
    objects = 0
    for lineno, raw in enumerate(lines, start=1):
        if max_line_chars is not None and len(raw) > max_line_chars:
            issues.append(_issue(
                source, lineno, "line-too-long",
                "line is %d chars, exceeds max %d" % (len(raw), max_line_chars),
            ))
        if raw.strip() == "":
            blanks += 1
            if not allow_blank_lines:
                issues.append(_issue(source, lineno, "blank-line", "blank line"))
            continue
        duplicates = []
        try:
            if reject_duplicate_keys:
                value = json.loads(raw, object_pairs_hook=_dup_recording_hook(duplicates))
            else:
                value = json.loads(raw)
        except json.JSONDecodeError as exc:
            issues.append(_issue(source, lineno, "parse-error", str(exc)))
            continue
        for key in duplicates:
            issues.append(_issue(
                source, lineno, "duplicate-key",
                "duplicate key: %s" % json.dumps(key),
            ))
        records += 1
        if not isinstance(value, dict):
            if require_objects:
                issues.append(_issue(
                    source, lineno, "non-object",
                    "top-level value is %s, expected object" % _type_name(value),
                ))
            continue
        objects += 1
        if require_keys:
            missing = [k for k in require_keys if k not in value]
            if missing:
                issues.append(_issue(
                    source, lineno, "missing-keys",
                    "missing required keys: " + ", ".join(missing),
                ))
    return {
        "source": source,
        "ok": not issues,
        "lines": len(lines),
        "blank_lines": blanks,
        "records": records,
        "objects": objects,
        "max_line_chars": max_line_chars,
        "reject_duplicate_keys": bool(reject_duplicate_keys),
        "issues": issues,
    }


def scan_paths(paths, require_keys=(), allow_blank_lines=True,
               require_objects=True, max_line_chars=None,
               reject_duplicate_keys=False):
    """Validate each path (str/Path). Unreadable files yield one
    io-error issue at line 0 instead of raising, so a batch scan
    still reports the rest. A negative max_line_chars raises
    ValueError before any file is read. All options, including
    require_objects, max_line_chars and reject_duplicate_keys, are
    forwarded to scan_text for every path.
    """
    _check_max(max_line_chars)
    results = []
    for path in paths:
        source = str(path)
        try:
            text = Path(path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            results.append({
                "source": source,
                "ok": False,
                "lines": 0,
                "blank_lines": 0,
                "records": 0,
                "objects": 0,
                "max_line_chars": max_line_chars,
                "reject_duplicate_keys": bool(reject_duplicate_keys),
                "issues": [_issue(source, 0, "io-error", str(exc))],
            })
            continue
        results.append(scan_text(
            text, source=source, require_keys=require_keys,
            allow_blank_lines=allow_blank_lines,
            require_objects=require_objects,
            max_line_chars=max_line_chars,
            reject_duplicate_keys=reject_duplicate_keys,
        ))
    return results


def format_issue(issue):
    return "%s:%s: %s: %s" % (issue["source"], issue["line"], issue["kind"], issue["message"])


def format_results(results):
    out = []
    for result in results:
        for issue in result["issues"]:
            out.append(format_issue(issue))
        status = "ok" if result["ok"] else "FAIL"
        out.append(
            "%s %s: lines=%d records=%d objects=%d blank_lines=%d issues=%d"
            % (status, result["source"], result["lines"], result["records"],
               result["objects"], result["blank_lines"], len(result["issues"]))
        )
    return "\n".join(out) + ("\n" if out else "")


def _parse_require_keys(values):
    keys = []
    for value in values or []:
        for part in str(value).split(","):
            part = part.strip()
            if part and part not in keys:
                keys.append(part)
    return tuple(keys)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Offline JSONL validator: parse errors, non-object values, blank lines, required keys, line length, duplicate keys (opt-in)."
    )
    parser.add_argument("paths", nargs="*", help="JSONL files to check; '-' reads stdin")
    parser.add_argument("--require-keys", action="append", default=None,
                        metavar="KEYS",
                        help="top-level keys every object must have; comma-separated, repeatable")
    parser.add_argument("--allow-blank-lines", dest="allow_blank_lines", action="store_true",
                        default=True, help="allow blank lines (default)")
    parser.add_argument("--no-allow-blank-lines", dest="allow_blank_lines", action="store_false",
                        help="report blank lines as issues")
    parser.add_argument("--allow-non-object", "--allow-top-level-non-object",
                        dest="require_objects", action="store_false",
                        default=True,
                        help="allow non-object top-level JSON values")
    parser.add_argument("--max-line-chars", dest="max_line_chars", type=int,
                        default=None, metavar="N",
                        help="flag lines longer than N characters as line-too-long (default: no limit)")
    parser.add_argument("--reject-duplicate-keys", dest="reject_duplicate_keys",
                        action="store_true", default=False,
                        help="flag repeated keys within one JSON object (default: off, last value wins)")
    parser.add_argument("--json", dest="json_output", action="store_true",
                        help="emit a JSON summary instead of text")
    args = parser.parse_args(argv)
    if args.max_line_chars is not None and args.max_line_chars < 0:
        parser.error("--max-line-chars must be >= 0")
    if not args.paths:
        parser.print_usage(sys.stderr)
        print("mt_jsonl_lint: error: no input files given", file=sys.stderr)
        return 2
    require_keys = _parse_require_keys(args.require_keys)
    results = []
    for path in args.paths:
        if path == "-":
            results.append(scan_text(
                sys.stdin.read(), source="<stdin>", require_keys=require_keys,
                allow_blank_lines=args.allow_blank_lines,
                require_objects=args.require_objects,
                max_line_chars=args.max_line_chars,
                reject_duplicate_keys=args.reject_duplicate_keys,
            ))
        else:
            results.extend(scan_paths(
                [path], require_keys=require_keys,
                allow_blank_lines=args.allow_blank_lines,
                require_objects=args.require_objects,
                max_line_chars=args.max_line_chars,
                reject_duplicate_keys=args.reject_duplicate_keys,
            ))
    ok = all(r["ok"] for r in results)
    if args.json_output:
        payload = {
            "ok": ok,
            "require_keys": list(require_keys),
            "max_line_chars": args.max_line_chars,
            "reject_duplicate_keys": bool(args.reject_duplicate_keys),
            "files": results,
            "issues": [i for r in results for i in r["issues"]],
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        sys.stdout.write(format_results(results))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
