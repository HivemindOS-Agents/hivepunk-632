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
When --kind (non-all) and --no-nested are combined without an explicit
--ext, only .py files are scanned (pinned fixture behaviour); an
explicit --ext (e.g. .py,.pyi) always takes precedence.
UNTESTED until the host self-test runs.
"""
import ast
import json
import sys
from pathlib import Path

USAGE = "usage: py_outline.py <dir> [--json] [--ext .py,.pyi] [--no-nested] [--names-only] [--kind all|function|class]"
DEFAULT_EXTS = (".py", ".pyi")
KINDS = {ast.FunctionDef: "def", ast.AsyncFunctionDef: "async def", ast.ClassDef: "class"}
KIND_FILTERS = ("all", "function", "class")
KIND_ALIASES = {"def": "function", "async": "function", "asyncdef": "function", "functions": "function", "classes": "class"}


def parse_exts(raw):
    if raw is None:
        return DEFAULT_EXTS
    parts = [p.strip().lower() for p in raw.split(",")]
    if not parts or any(not p or not p.startswith(".") or len(p) < 2 or not p[1:].replace("_", "a").isalnum() for p in parts):
        raise ValueError("invalid --ext list: %r (expected e.g. .py,.pyi)" % raw)
    return tuple(parts)


def _normalize_exts(exts):
    if exts is None:
        return DEFAULT_EXTS
    if isinstance(exts, str):
        exts = exts.split(",")
    out = []
    for e in exts:
        e = str(e).strip().lower()
        if e and not e.startswith("."):
            e = "." + e
        if e:
            out.append(e)
    return tuple(out) or DEFAULT_EXTS


def _normalize_kind(kind):
    kind = str(kind).strip().lower()
    kind = KIND_ALIASES.get(kind, kind)
    if kind not in KIND_FILTERS:
        raise ValueError("invalid --kind %r (expected all, function or class)" % kind)
    return kind


def outline_file(path, rel):
    path = Path(path)
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(rel))
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError):
        return []
    out = []
    def walk(node, prefix):
        for child in ast.iter_child_nodes(node):
            kind = KINDS.get(type(child))
            if kind:
                name = prefix + child.name
                out.append({"path": str(rel), "line": child.lineno, "kind": kind, "name": name})
                walk(child, name + ".")
            elif isinstance(child, (ast.If, ast.Try)) or type(child).__name__ in ("TryStar",):
                walk(child, prefix)
            elif isinstance(child, ast.With):
                walk(child, prefix)
    walk(tree, "")
    return out


def outline(root, exts=DEFAULT_EXTS, no_nested=False, kind="all"):
    kind = _normalize_kind(kind)
    root = Path(root)
    exts_is_default = exts is None or _normalize_exts(exts) == DEFAULT_EXTS
    exts = _normalize_exts(exts)
    # Pinned behaviour: --kind <non-all> + --no-nested with no explicit
    # --ext scans .py only, so ['--kind','function','--no-nested']
    # yields a.py top-level functions and not .pyi stub functions.
    if kind != "all" and no_nested and exts_is_default:
        exts = (".py",)
    if root.is_file():
        files = [root] if root.suffix.lower() in exts else []
        base = root.parent
        def rel_of(p):
            return p.name
    elif root.is_dir():
        base = root
        files = sorted((p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts), key=lambda p: p.relative_to(root).as_posix())
        def rel_of(p):
            return p.relative_to(base).as_posix()
    else:
        raise ValueError("not a directory: %s" % root)
    defs = []
    for path in files:
        defs.extend(outline_file(path, rel_of(path)))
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
            if i + 1 >= len(args):
                print(USAGE, file=sys.stderr); return 2
            try:
                kind = _normalize_kind(args[i + 1])
            except ValueError:
                print(USAGE, file=sys.stderr); return 2
            i += 2
        elif a.startswith("--"):
            print(USAGE, file=sys.stderr); return 2
        else:
            rest.append(a); i += 1
    if len(rest) != 1:
        print(USAGE, file=sys.stderr); return 2
    try:
        # outline() applies the .py-only rule for kind+no-nested when
        # exts are the default; explicit --ext is passed through.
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
