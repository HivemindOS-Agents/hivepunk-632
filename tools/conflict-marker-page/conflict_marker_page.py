#!/usr/bin/env python3
"""Offline stdlib conflict-marker scanner; mirrors app/index.html. Input is data only.
Kinds: CONFLICT_OPEN (^<{7,}(space|end)), CONFLICT_BASE (^\\|{7,}),
CONFLICT_SEP (stripped line exactly =======), CONFLICT_CLOSE (^>{7,}).
"""
import json, re, sys
from pathlib import Path
SEP = "======="
KINDS = ("CONFLICT_OPEN", "CONFLICT_BASE", "CONFLICT_SEP", "CONFLICT_CLOSE")
_OPEN = re.compile(r"^<{7,}(\s|$)")
_BASE = re.compile(r"^\|{7,}(\s|$)")
_CLOSE = re.compile(r"^>{7,}(\s|$)")
MARKED_SAMPLE = "<<<<<<< HEAD\ny = 2\n=======\ny = 3\n>>>>>>> feature\n"
CLEAN_SAMPLE = "x = 1\nprint(x)\n"
REPORT_SEP = "---"
__all__ = ["SEP","KINDS","MARKED_SAMPLE","CLEAN_SAMPLE","REPORT_SEP","kind_of","scan_text","scan_file","count_markers","handle_files","build_report","main"]

def kind_of(line):
    if line.strip() == SEP: return "CONFLICT_SEP"
    if _OPEN.match(line): return "CONFLICT_OPEN"
    if _BASE.match(line): return "CONFLICT_BASE"
    if _CLOSE.match(line): return "CONFLICT_CLOSE"
    return None

def scan_text(text, source="<text>"):
    findings=[]; counts={k:0 for k in KINDS}
    for i,line in enumerate(str(text).splitlines(),1):
        k=kind_of(line)
        if k is None: continue
        counts[k]+=1
        s=line.strip(); s=s[:117]+"..." if len(s)>120 else s
        findings.append({"source":source,"line":i,"kind":k,"detail":s})
    findings.sort(key=lambda x:(x["line"],x["kind"],x["detail"]))
    has=bool(findings)
    return {"source":source,"file":source,"ok":not has,"counts":counts,"total":len(findings),"markerCount":len(findings),"findings":findings,"markers":findings,"status":"Conflicted" if has else "Clean","hasConflict":has,"conflicted":has}

def scan_file(name, text=None):
    """scan_file(name, text) mirrors scan_text; scan_file(path) reads path."""
    if text is None:
        p=Path(str(name))
        return scan_text(p.read_text(encoding="utf-8"), str(name))
    return scan_text(text, name)

def count_markers(text):
    """Return total marker count in text (int)."""
    return scan_text(text)["total"]

def handle_files(items):
    results=[scan_text(t,n) for n,t in items]
    counts={k:sum(x["counts"][k] for x in results) for k in KINDS}
    findings=[y for x in results for y in x["findings"]]
    return {"ok":not findings,"counts":counts,"total":len(findings),"findings":findings,"results":results}

def build_report(results):
    lines=["conflict-marker-page report"]
    for r in results:
        c=r["counts"]
        lines.append(f"{r['source']}: total={r['total']} <<<<<<<={c['CONFLICT_OPEN']} |||||||={c['CONFLICT_BASE']} ======={c['CONFLICT_SEP']} >>>>>>>={c['CONFLICT_CLOSE']}")
    total=sum(r["total"] for r in results)
    for r in results:
        for f in r["findings"]: lines.append(f"{f['source']}:{f['line']}: {f['kind']}: {f['detail']}")
    lines.append(("ok" if total==0 else "FAIL")+f" markers={total}")
    return "\n".join(lines)+"\n"

def _demo():
    results=[scan_text(MARKED_SAMPLE,"marked-sample"), scan_text(CLEAN_SAMPLE,"clean-sample")]
    for r in results:
        print("%s: %s (%d marker(s))" % (r["file"], r["status"], r["markerCount"]))
    print(build_report(results), end="")
    return 0

def _read(name,cache):
    if name=="-":
        if cache[0] is None: cache[0]=sys.stdin.read()
        return cache[0]
    with open(name,encoding="utf-8") as f: return f.read()

def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    if not argv: return _demo()
    fmt="text"; report=False; files=[]; i=0
    while i<len(argv):
        a=argv[i]
        if a=="--format":
            i+=1
            if i>=len(argv): print("usage: conflict_marker_page.py [--format text|json] [--report] file...",file=sys.stderr); return 2
            fmt=argv[i]
        elif a.startswith("--format="): fmt=a[9:]
        elif a=="--report": report=True
        elif a in ("-h","--help"): print("usage: conflict_marker_page.py [--format text|json] [--report] file..."); return 0
        elif a.startswith("-") and a!="-": print("unknown option: %s"%a,file=sys.stderr); return 2
        else: files.append(a)
        i+=1
    if fmt not in ("text","json"): print("bad --format: %s"%fmt,file=sys.stderr); return 2
    if not files: print("usage: conflict_marker_page.py [--format text|json] [--report] file...",file=sys.stderr); return 2
    results=[]; code=0; cache=[None]
    for name in files:
        try: text=_read(name,cache)
        except Exception as e:
            results.append({"source":name,"file":name,"ok":False,"counts":{k:0 for k in KINDS},"total":0,"markerCount":0,"findings":[],"markers":[],"status":"error: %s"%e,"hasConflict":False,"conflicted":False}); code=2; continue
        r=scan_text(text,name); results.append(r)
        if r["hasConflict"] and code==0: code=1
    if fmt=="json": print(json.dumps(results))
    elif report: print(build_report(results),end="")
    else:
        for r in results: print("%s: %s (%d marker(s))"%(r["file"],r["status"],r["markerCount"]))
    return code
if __name__=="__main__": sys.exit(main())
