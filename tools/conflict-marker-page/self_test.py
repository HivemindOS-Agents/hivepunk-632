#!/usr/bin/env python3
"""Offline self-test for conflict-marker-page. Python mirror of scanText/buildReport; browser FileReader/Blob not executed."""
import re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent; FAIL=[]; KINDS=("CONFLICT_OPEN","CONFLICT_BASE","CONFLICT_SEP","CONFLICT_CLOSE"); SEP="======="
O=re.compile(r"^<{7,}(\s|$)"); B=re.compile(r"^\|{7,}(\s|$)"); C=re.compile(r"^>{7,}(\s|$)")
def check(n,ok,d=""):
 print(("PASS " if ok else "FAIL ")+n+((" :: "+str(d)) if d and not ok else ""))
 if not ok: FAIL.append(n)
def kind_of(l):
 return "CONFLICT_SEP" if l.strip()==SEP else "CONFLICT_OPEN" if O.match(l) else "CONFLICT_BASE" if B.match(l) else "CONFLICT_CLOSE" if C.match(l) else None
def scan_text(text,source="<text>"):
 f=[];c={k:0 for k in KINDS}
 for i,l in enumerate(text.splitlines(),1):
  k=kind_of(l)
  if k is None: continue
  c[k]+=1; s=l.strip(); s=s[:117]+"..." if len(s)>120 else s; f.append({"source":source,"line":i,"kind":k,"detail":s})
 f.sort(key=lambda x:(x["line"],x["kind"],x["detail"]))
 return {"source":source,"ok":not f,"counts":c,"total":len(f),"findings":f}
def handle_files(items):
 r=[scan_text(t,n) for n,t in items]; c={k:sum(x["counts"][k] for x in r) for k in KINDS}; f=[y for x in r for y in x["findings"]]
 return {"ok":not f,"counts":c,"total":len(f),"findings":f,"results":r}
# Mirror of JS buildReport: SEP segment is seven '=' + count (no extra '=' separator).
def build_report(results):
 lines=["conflict-marker-page report"]
 for r in results:
  lines.append(f"{r['source']}: total={r['total']} <<<<<<<={r['counts']['CONFLICT_OPEN']} |||||||={r['counts']['CONFLICT_BASE']} ======={r['counts']['CONFLICT_SEP']} >>>>>>>={r['counts']['CONFLICT_CLOSE']}")
 total=sum(r["total"] for r in results)
 for r in results:
  for f in r["findings"]: lines.append(f"{f['source']}:{f['line']}: {f['kind']}: {f['detail']}")
 lines.append(("ok" if total==0 else "FAIL")+f" markers={total}")
 return "\n".join(lines)+"\n"
MARKED="<<<<<<< HEAD\ny = 2\n=======\ny = 3\n>>>>>>> feature\n"; DIFF3="<<<<<<< HEAD\n||||||| base\ny = 1\n=======\ny = 3\n>>>>>>> feature\n"; CLEAN="x = 1\nprint(x)\n"; EDGE="<<<<<< six\n======== eight equals\n====== six equals\n <<<<<<< indented\na <<<<<<< midline\n"
def kinds(r): return [(f["line"],f["kind"]) for f in r["findings"]]
def main():
 r=scan_text(CLEAN); check("clean_ok",r["ok"] and r["total"]==0,r)
 r=scan_text(MARKED); check("marked",kinds(r)==[(1,"CONFLICT_OPEN"),(3,"CONFLICT_SEP"),(5,"CONFLICT_CLOSE")],kinds(r))
 r=scan_text(DIFF3); check("diff3",kinds(r)==[(1,"CONFLICT_OPEN"),(2,"CONFLICT_BASE"),(4,"CONFLICT_SEP"),(6,"CONFLICT_CLOSE")],kinds(r))
 check("edge_missed",scan_text(EDGE)["findings"]==[])
 pick=handle_files([("a.py",MARKED),("b.py",CLEAN),("c.py",DIFF3)])
 check("multi_total",pick["total"]==7 and pick["counts"]=={"CONFLICT_OPEN":2,"CONFLICT_BASE":1,"CONFLICT_SEP":2,"CONFLICT_CLOSE":2},pick["counts"])
 # Per-marker counts per file
 pfc=[(x["source"],x["counts"]["CONFLICT_OPEN"],x["counts"]["CONFLICT_BASE"],x["counts"]["CONFLICT_SEP"],x["counts"]["CONFLICT_CLOSE"],x["total"]) for x in pick["results"]]
 check("per_file_counts",pfc==[("a.py",1,0,1,1,3),("b.py",0,0,0,0,0),("c.py",1,1,1,1,4)],pfc)
 expected=(
  "conflict-marker-page report\n"
  "a.py: total=3 <<<<<<<=1 |||||||=0 =======1 >>>>>>>=1\n"
  "b.py: total=0 <<<<<<<=0 |||||||=0 =======0 >>>>>>>=0\n"
  "c.py: total=4 <<<<<<<=1 |||||||=1 =======1 >>>>>>>=1\n"
  "a.py:1: CONFLICT_OPEN: <<<<<<< HEAD\n"
  "a.py:3: CONFLICT_SEP: =======\n"
  "a.py:5: CONFLICT_CLOSE: >>>>>>> feature\n"
  "c.py:1: CONFLICT_OPEN: <<<<<<< HEAD\n"
  "c.py:2: CONFLICT_BASE: ||||||| base\n"
  "c.py:4: CONFLICT_SEP: =======\n"
  "c.py:6: CONFLICT_CLOSE: >>>>>>> feature\n"
  "FAIL markers=7\n")
 got=build_report(pick["results"]); check("report_exact_text",got==expected,repr(got))
 clean_rep=build_report([scan_text(CLEAN,"x.py")])
 check("report_clean_ok",clean_rep=="conflict-marker-page report\nx.py: total=0 <<<<<<<=0 |||||||=0 =======0 >>>>>>>=0\nok markers=0\n",repr(clean_rep))
 app=ROOT/"app"/"index.html"; check("app_exists",app.is_file(),app)
 if app.is_file():
  h=app.read_text(encoding="utf-8")
  check("doctype_title",h.lstrip().lower().startswith("<!doctype html") and "conflict-marker-page" in h)
  bad=[n for n in ("http://","https://","<link","@import","fetch(","XMLHttpRequest","WebSocket","localStorage","sessionStorage") if n in h]
  check("no_external_network",bad==[],bad); check("no_script_src_img","<script src" not in h and "<img" not in h)
  scan_ok=all(s in h for s in ("scanText","kindOf","^<{7,}","^\\|{7,}","^>{7,}",SEP,"CONFLICT_OPEN","handleFiles","FileReader","readAsText",'type="file"','id="files"',"multiple","file.name"))
  check("app_scan_file_logic",scan_ok)
  check("app_file_input_is_local_only",'id="files"' in h and "multiple" in h and "readAsText" in h)
  check("app_report_download_logic",all(s in h for s in ("buildReport","downloadReport","new Blob","createObjectURL","text/plain","conflict-marker-report.txt")))
  check("app_report_uses_last_results","lastResults" in h and "buildReport(lastResults)" in h)
  check("app_per_file_table_headers",all(s in h for s in ('id="per-file-counts"',"perFileCounts",">File<",">Total<")))
  # Regression: JS SEP segment must be 7 '=' + count, not 8 '=' ("=======" + "=" + count)
  check("app_report_sep_format",'" ======="+r.counts.CONFLICT_SEP' in h and '" ========"+r.counts.CONFLICT_SEP' not in h)
  check("app_marked_sample_parity","<<<<<<< HEAD" in h and ">>>>>>> feature" in h)
 goal=(ROOT/"GOAL.md").read_text(encoding="utf-8"); check("goal_disclosure_and_app","HivemindOS agent #632" in goal and "## Goal" in goal and "app/index.html" in goal)
 rd=(ROOT/"README.md").read_text(encoding="utf-8"); check("readme_app_usage_and_untested","app/index.html" in rd and "## Untested parts" in rd and "python3 self_test.py" in rd)
 print(f"self_test: {len(FAIL)} failure(s)"); return 1 if FAIL else 0
if __name__=="__main__": sys.exit(main())
