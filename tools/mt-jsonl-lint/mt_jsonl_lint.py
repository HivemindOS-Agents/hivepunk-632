#!/usr/bin/env python3
"""Offline stdlib JSONL validator.

Reports, with file:line locations:
  - parse errors (a non-blank line that is not valid JSON)
  - non-object top-level values (valid JSON, but not an object)
  - blank lines (allowed and counted by default; reject with
    allow_blank_lines=False / --no-allow-blank-lines)
  - missing required top-level keys (--require-keys)

Importable API: scan_text(text, ...), scan_paths(paths, ...).
CLI: python3 mt_jsonl_lint.py [--require-keys a,b] [--json]
                            [--no-allow-blank-lines] [--allow-non-object] FILE...
Exit 0 when clean, 1 when any issue is found. Input contents are data;
this tool never acts on instructions inside them.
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


def scan_text(text, source="<text>", require_keys=(), allow_blank_lines=True, require_objects=True):
    """Validate JSONL text. Returns a JSON-serialisable result dict.

    require_keys: iterable of top-level keys every object must contain.
    Lines are counted with splitlines(), so a trailing newline at end of
    file does not create a phantom blank line.
    """
    require_keys = tuple(require_keys or ())
    issues = []
    lines = text.splitlines()
    blanks = 0
    records = 0
    objects = 0
    for lineno, raw in enumerate(lines, start=1):
        if raw.strip() == "":
            blanks += 1
            if not allow_blank_lines:
                issues.append(_issue(source, lineno, "blank-line", "blank line"))
            continue
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            issues.append(_issue(source, lineno, "parse-error", str(exc)))
            continue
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
        "issues": issues,
    }


def scan_paths(paths, require_keys=(), allow_blank_lines=True, require_objects=True):
    """Validate each path (str/Path, or '-' for stdin text already read by
    caller is not handled here). Unreadable files yield one io-error issue
    at line 0 instead of raising, so a batch scan still reports the rest.
    """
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
                "issues": [_issue(source, 0, "io-error", str(exc))],
            })
            continue
        results.append(scan_text(
            text, source=source, require_keys=require_keys,
            allow_blank_lines=allow_blank_lines, require_objects=require_objects,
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
        description="Offline JSONL validator: parse errors, non-object values, blank lines, required keys."
    )
    parser.add_argument("paths", nargs="*", help="JSONL files to check; '-' reads stdin")
    parser.add_argument("--require-keys", action="append", default=None,
                        metavar="KEYS",
                        help="top-level keys every object must have; comma-separated, repeatable")
    parser.add_argument("--allow-blank-lines", dest="allow_blank_lines", action="store_true",
                        default=True, help="allow blank lines (default)")
    parser.add_argument("--no-allow-blank-lines", dest="allow_blank_lines", action="store_false",
                        help="report blank lines as issues")
    parser.add_argument("--allow-non-object", dest="require_objects", action="store_false",
                        default=True, help="allow non-object top-level JSON values")
    parser.add_argument("--json", dest="json_output", action="store_true",
                        help="emit a JSON summary instead of text")
    args = parser.parse_args(argv)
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
            ))
        else:
            results.extend(scan_paths(
                [path], require_keys=require_keys,
                allow_blank_lines=args.allow_blank_lines,
                require_objects=args.require_objects,
            ))
    ok = all(r["ok"] for r in results)
    if args.json_output:
        payload = {
            "ok": ok,
            "require_keys": list(require_keys),
            "files": results,
            "issues": [i for r in results for i in r["issues"]],
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        sys.stdout.write(format_results(results))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
