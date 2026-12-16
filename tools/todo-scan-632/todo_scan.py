#!/usr/bin/env python3
"""Offline TODO/FIXME marker scanner, stdlib-only. Inputs are data only.

Scans text files for markers such as TODO, FIXME, XXX, HACK and BUG
on whole words, reporting file, line number, label and line text.
Exit: 0 markers found, 1 no markers, 2 usage / unreadable input.
"""
import json, re, sys
from pathlib import Path
__all__ = ["check_text", "check_file", "scan_text", "scan_file", "scan_dir", "scan", "find_markers", "main"]
DEFAULT_LABELS = ["TODO", "FIXME", "XXX", "HACK", "BUG"]
DEFAULT_EXTS = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".java", ".c", ".h", ".cpp", ".go", ".rs", ".rb", ".sh", ".md", ".txt", ".html", ".css", ".sql", ".yaml", ".yml", ".toml", ".json"}
_SKIP_DIRS = {".git", "__pycache__", ".hg", ".svn", "node_modules"}

def _labels(labels):
    if labels is None:
        return list(DEFAULT_LABELS)
    if isinstance(labels, str):
        labels = [p.strip() for p in labels.split(",") if p.strip()]
    out = []
    for lab in labels:
        lab = str(lab).strip().upper()
        if lab and lab not in out:
            out.append(lab)
    return out

def _pattern(labels):
    labs = _labels(labels)
    if not labs:
        return None
    return re.compile(r"\b(" + "|".join(re.escape(l) for l in labs) + r")\b")

def scan_text(text, filename="", labels=None):
    problems = []
    findings = []
    if isinstance(text, bytes):
        try:
            text = text.decode("utf-8")
        except UnicodeDecodeError as exc:
            return {"ok": False, "found": False, "count": 0, "findings": [], "problems": ["not valid UTF-8: %s" % exc], "files": [filename] if filename else [], "file": filename, "by_label": {}}
    pat = _pattern(labels)
    if pat is None:
        return {"ok": True, "found": False, "count": 0, "findings": [], "problems": problems, "files": [filename] if filename else [], "file": filename, "by_label": {}}
    by_label = {}
    for lineno, line in enumerate(str(text).splitlines(), 1):
        for m in pat.finditer(line):
            lab = m.group(1)
            by_label[lab] = by_label.get(lab, 0) + 1
            findings.append({"file": filename, "path": filename, "line": lineno, "lineno": lineno, "label": lab, "text": line.strip()})
    return {"ok": not problems, "found": bool(findings), "count": len(findings), "findings": findings, "problems": problems, "files": [filename] if filename else [], "file": filename, "by_label": by_label}

def check_text(text, filename="", labels=None):
    return scan_text(text, filename=filename, labels=labels)

def scan_file(path, labels=None):
    p = Path(path)
    try:
        data = p.read_bytes()
    except OSError as exc:
        return {"ok": False, "found": False, "count": 0, "findings": [], "problems": ["unreadable input: %s" % exc], "files": [], "file": str(path), "by_label": {}}
    rep = scan_text(data, filename=str(path), labels=labels)
    rep["file"] = str(path)
    return rep

def check_file(path, labels=None):
    return scan_file(path, labels=labels)

def _ext_set(exts):
    if exts is None:
        return set(DEFAULT_EXTS)
    if isinstance(exts, str):
        exts = [p.strip() for p in exts.split(",") if p.strip()]
    out = set()
    for e in exts:
        e = str(e).strip().lower()
        if not e:
            continue
        out.add(e if e.startswith(".") else "." + e)
    return out

def scan_dir(path, labels=None, exts=None):
    root = Path(path)
    wanted = _ext_set(exts)
    findings, problems, files, by_label = [], [], [], {}
    if not root.is_dir():
        return {"ok": False, "found": False, "count": 0, "findings": [], "problems": ["unreadable input: %s" % path], "files": [], "file": str(path), "by_label": {}}
    for p in sorted(root.rglob("*")):
        if any(part in _SKIP_DIRS or part.startswith(".") and part not in (".",) for part in p.relative_to(root).parts[:-1]):
            continue
        if not p.is_file():
            continue
        if wanted and p.suffix.lower() not in wanted:
            continue
        rep = scan_file(str(p), labels=labels)
        problems.extend(rep["problems"])
        if rep["problems"]:
            continue
        files.append(str(p))
        findings.extend(rep["findings"])
        for k, v in rep["by_label"].items():
            by_label[k] = by_label.get(k, 0) + v
    return {"ok": not problems, "found": bool(findings), "count": len(findings), "findings": findings, "problems": problems, "files": files, "file": str(path), "by_label": by_label}

def scan(path, labels=None, exts=None):
    p = Path(path)
    if p.is_dir():
        return scan_dir(path, labels=labels, exts=exts)
    return scan_file(path, labels=labels)

find_markers = scan_text

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, pos, exts, labels = "text", [], None, None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: todo_scan.py [--format text|json] [--exts .py,.txt] [--labels TODO,FIXME] PATH...")
            return 0
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a == "--exts":
            i += 1; exts = argv[i] if i < len(argv) else ""
        elif a.startswith("--exts="): exts = a.split("=", 1)[1]
        elif a == "--labels":
            i += 1; labels = argv[i] if i < len(argv) else ""
        elif a.startswith("--labels="): labels = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or not pos:
        print("usage: todo_scan.py [--format text|json] [--exts .py,.txt] [--labels TODO,FIXME] PATH...", file=sys.stderr); return 2
    if labels is not None and not _labels(labels):
        print("usage: --labels needs at least one label", file=sys.stderr); return 2
    reports = []
    for p in pos:
        if not Path(p).exists():
            print("unreadable input: %s" % p, file=sys.stderr); return 2
        reports.append(scan(p, labels=labels, exts=exts))
    findings, problems, files, by_label = [], [], [], {}
    for r in reports:
        findings.extend(r["findings"]); problems.extend(r["problems"]); files.extend(r["files"])
        for k, v in r["by_label"].items(): by_label[k] = by_label.get(k, 0) + v
    if problems:
        for p in problems: print("PROBLEM: %s" % p, file=sys.stderr)
        return 2
    if fmt == "json":
        print(json.dumps({"ok": True, "found": bool(findings), "count": len(findings), "findings": findings, "files": files, "by_label": by_label, "problems": []}, indent=2))
    else:
        for f in findings:
            print("%s:%d: %s: %s" % (f["file"], f["line"], f["label"], f["text"]))
    return 0 if findings else 1

if __name__ == "__main__":
    sys.exit(main())
