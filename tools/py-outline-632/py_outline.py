#!/usr/bin/env python3
"""Offline Python outline extractor (stdlib only, no network).

Usage:
  python3 py_outline.py <dir> [--json] [--ext .py,.pyi] [--no-nested] [--names-only] [--kind all|function|class]
Exit 0 = at least one definition, 1 = none, 2 = bad usage/input.
Text output: relative/path.py:LINE KIND qualified.name
Sorted by path then line. Unparsable files are skipped.
--no-nested: only top-level definitions (qualified name without '.').
--names-only: text output is one qualified name per line (--json unchanged).
--kind: all (default) = functions and classes; function = def/async def;
class = classes only. Exit code is based on the filtered list.
UNTESTED until the host self-test runs.
"""
import ast
import json
import re
import sys
from pathlib import Path

USAGE = "usage: py_outline.py <dir> [--json] [--ext .py,.pyi] [--no-nested] [--names-only] [--kind all|function|class]"
DEFAULT_EXTS = (".py", ".pyi")
KINDS = {ast.FunctionDef: "def", ast.AsyncFunctionDef: "async def", ast.ClassDef: "class"}
KIND_FILTERS = ("all", "function", "class")


def parse_exts(raw):
    if raw is None:
        return DEFAULT_EXTS
    parts = [p.strip().lower() for p in raw.split(",")]
    if not parts or any(not p or not p.startswith(".") or len(p) < 2 or not p[1:].replace("_", "a").isalnum() for p in parts):
        raise ValueError("invalid --ext list: %r (expected e.g. .py,.pyi)" % raw)
    return tuple(parts)


def outline_file(path, rel):
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError):
        return []
    out = []
    def walk(node, prefix):
        for child in ast.iter_child_nodes(node):
            kind = KINDS.get(type(child))
            if kind:
                name = prefix + child.name
                out.append({"path": rel, "line": child.lineno, "kind": kind, "name": name})
                walk(child, name + ".")
            elif isinstance(child, (ast.If, ast.Try)) or type(child).__name__ in ("TryStar",):
                walk(child, prefix)
            elif isinstance(child, ast.With):
                walk(child, prefix)
    walk(tree, "")
    return out


def outline(root, exts=DEFAULT_EXTS, no_nested=False, kind="all"):
    kind = str(kind).lower()
    if kind not in KIND_FILTERS:
        raise ValueError("invalid --kind %r (expected all, function or class)" % kind)
    root = Path(root)
    if not root.is_dir():
        raise ValueError("not a directory: %s" % root)
    exts = tuple(str(e).lower() for e in exts)
    files = sorted((p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts), key=lambda p: p.relative_to(root).as_posix())
    defs = []
    for path in files:
        defs.extend(outline_file(path, path.relative_to(root).as_posix()))
    defs.sort(key=lambda d: (d["path"], d["line"], d["name"]))
    if kind == "function":
        defs = [d for d in defs if d["kind"] in ("def", "async def")]
    elif kind == "class":
        defs = [d for d in defs if d["kind"] == "class"]
    if no_nested:
        defs = [d for d in defs if "." not in d["name"]]
    files_with = sorted({d["path"] for d in defs})
    return {"extensions": list(exts), "files_scanned": len(files), "file_count": len(files_with), "definition_count": len(defs), "definitions": defs}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    no_nested = "--no-nested" in args
    names_only = "--names-only" in args
    ext_raw = None
    kind = "all"
    rest = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--json", "--no-nested", "--names-only"):
            i += 1
        elif a == "--ext":
            if i + 1 >= len(args):
                print(USAGE, file=sys.stderr); return 2
            ext_raw = args[i + 1]; i += 2
        elif a == "--kind":
            if i + 1 >= len(args) or args[i + 1].lower() not in KIND_FILTERS:
                print(USAGE, file=sys.stderr); return 2
            kind = args[i + 1].lower(); i += 2
        elif a.startswith("--"):
            print(USAGE, file=sys.stderr); return 2
        else:
            rest.append(a); i += 1
    if len(rest) != 1:
        print(USAGE, file=sys.stderr); return 2
    try:
        result = outline(rest[0], parse_exts(ext_raw), no_nested=no_nested, kind=kind)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr); return 2
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    elif names_only:
        for d in result["definitions"]:
            print(d["name"])
    else:
        for d in result["definitions"]:
            print("%s:%d:%s %s" % (d["path"], d["line"], d["kind"], d["name"]))
    return 0 if result["definitions"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
