#!/usr/bin/env python3
"""Print a names-only outline of Python source files (stdlib only, no network).

Default: top-level function/class/import/assignment names with line
numbers, nested definitions excluded, bodies/docstrings not shown.
Directories are walked recursively (sorted) for files with the chosen
extensions (default .py).

Usage:
  python3 py_outline.py FILE_OR_DIR [FILE_OR_DIR ...] [--kind KIND]
  python3 py_outline.py PATH --json [--ext .py,.pyi] [--nested]
Kinds: all (default), def/function/func, class, import, assign/var,
none (matches nothing). Aliases are accepted.
Exit 0 = at least one entry matches the (filtered) selection,
1 = no entries match after filtering (incl. --kind none / empty file),
2 = usage error, unreadable file, or syntax error.
UNTESTED until the host self-test runs; see README.md.
"""
import ast
import json
import sys
from pathlib import Path

USAGE = "usage: py_outline.py <path> [path ...] [--kind KIND] [--ext EXT] [--json] [--nested] [--names-only]"
KIND_ALIASES = {
    "all": "all", "any": "all", "*": "all",
    "def": "def", "defs": "def", "function": "def", "functions": "def",
    "func": "def", "funcs": "def", "method": "def", "methods": "def",
    "class": "class", "classes": "class",
    "import": "import", "imports": "import",
    "assign": "assign", "assignment": "assign", "assignments": "assign",
    "var": "assign", "vars": "assign", "variable": "assign",
    "variables": "assign", "name": "assign", "names": "assign",
    "none": "none", "nothing": "none",
}


def _normalize_kind(kind):
    """Normalize a kind alias (CLI or direct API) to its canonical form."""
    if kind is None:
        return "all"
    raw = str(kind).strip().lower()
    if raw == "":
        return "all"
    normalized = KIND_ALIASES.get(raw)
    if normalized is None:
        raise ValueError("unknown kind: %r" % (kind,))
    return normalized


def _kind_of(node):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return "def"
    if isinstance(node, ast.ClassDef):
        return "class"
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return "import"
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        return "assign"
    return None


def _names_of(node, kind):
    if kind in ("def", "class"):
        return [node.name]
    if isinstance(node, ast.Import):
        return [a.asname or a.name.split('.')[0] for a in node.names]
    if isinstance(node, ast.ImportFrom):
        return [a.asname or a.name for a in node.names]
    if isinstance(node, ast.Assign):
        out = []
        for t in node.targets:
            if isinstance(t, ast.Name):
                out.append(t.id)
            elif isinstance(t, ast.Tuple):
                out.extend(e.id for e in t.elts if isinstance(e, ast.Name))
        return out
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id]
    return []


def outline_source(source, filename="<string>", kind="all", nested=False):
    """Return list of dicts {file,name,kind,line} for matching entries.

    ``kind`` accepts the same aliases as --kind on the CLI (e.g.
    "function"/"func" -> "def", "var" -> "assign", "imports" ->
    "import"), case-insensitively; unknown kinds raise ValueError.
    """
    kind = _normalize_kind(kind)
    nested = bool(nested)
    tree = ast.parse(source, filename=filename)
    if kind == "none":
        return []
    out = []

    def visit(body, top):
        for node in body:
            k = _kind_of(node)
            if k and (kind == "all" or kind == k):
                for nm in _names_of(node, k):
                    out.append({"file": filename, "name": nm, "kind": k, "line": node.lineno})
            if nested or top:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if nested:
                        visit(node.body, False)
                    elif top and isinstance(node, ast.ClassDef):
                        pass  # class members are nested: excluded by default
                elif nested:
                    for child in ast.iter_child_nodes(node):
                        if isinstance(child, ast.stmt):
                            visit([child], False)
    visit(tree.body, True)
    return out


def collect_files(paths, exts):
    files = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            for f in sorted(path.rglob("*")):
                if f.is_file() and f.suffix in exts:
                    files.append(f)
        elif path.is_file():
            files.append(path)
        else:
            raise OSError("no such file or directory: %s" % p)
    return files


def filter_explicit(files, exts, from_dir):
    return files


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    nested = "--nested" in args
    names_only = "--names-only" in args  # default behaviour; accepted flag
    kind_raw = "all"
    exts = {".py"}
    paths = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--kind", "--ext"):
            if i + 1 >= len(args):
                print(USAGE, file=sys.stderr); return 2
            val = args[i + 1]
            if a == "--kind":
                kind_raw = val
            else:
                exts = set()
                for part in val.split(","):
                    part = part.strip()
                    if part:
                        exts.add(part if part.startswith(".") else "." + part)
                if not exts:
                    print(USAGE, file=sys.stderr); return 2
            i += 2; continue
        if a.startswith("--kind="):
            kind_raw = a.split("=", 1)[1]; i += 1; continue
        if a.startswith("--ext="):
            val = a.split("=", 1)[1]
            exts = set((p.strip() if p.strip().startswith(".") else "." + p.strip()) for p in val.split(",") if p.strip())
            i += 1; continue
        if a in ("--json", "--nested", "--names-only"):
            i += 1; continue
        if a.startswith("--"):
            print(USAGE, file=sys.stderr); return 2
        paths.append(a); i += 1
    try:
        kind = _normalize_kind(kind_raw)
    except ValueError:
        print(USAGE, file=sys.stderr); return 2
    if not paths:
        print(USAGE, file=sys.stderr); return 2
    files = []
    try:
        for p in paths:
            path = Path(p)
            if path.is_dir():
                files.extend(f for f in sorted(path.rglob("*")) if f.is_file() and f.suffix in exts)
            elif path.is_file():
                files.append(path)
            else:
                raise OSError("no such file or directory: %s" % p)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr); return 2
    entries = []
    for f in files:
        try:
            source = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s" % (f, exc), file=sys.stderr); return 2
        try:
            got = outline_source(source, filename=str(f), kind=kind, nested=nested)
        except SyntaxError as exc:
            print("error: %s: %s" % (f, exc), file=sys.stderr); return 2
        entries.extend(got)
    if json_mode:
        print(json.dumps(entries, indent=2))
    else:
        for e in entries:
            print("%s:%d:%s:%s" % (e["file"], e["line"], e["kind"], e["name"]))
    return 0 if entries else 1


if __name__ == "__main__":
    raise SystemExit(main())
