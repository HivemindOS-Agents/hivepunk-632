#!/usr/bin/env python3
"""Offline self-test for drop-conflict-scan. Python mirror of scanText/handleFiles/drag-drop path; browser drag events/FileReader not executed."""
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
 """Mirror of JS handleFiles: items is picker/dropped (name,text) list, order preserved."""
 r=[scan_text(t,n) for n,t in items]; c={k:sum(x["counts"][k] for x in r) for k in KINDS}; f=[y for x in r for y in x["findings"]]
 return {"ok":not f,"counts":c,"total":len(f),"findings":f,"results":r}
MARKED="<<<<<<< HEAD\ny = 2\n=======\ny = 3\n>>>>>>> feature\n"; DIFF3="<<<<<<< HEAD\n||||||| base\ny = 1\n=======\ny = 3\n>>>>>>> feature\n"; CLEAN="x = 1\nprint(x)\n"; EDGE="<<<<<< six\n======== eight equals\n====== six equals\n <<<<<<< indented\na <<<<<<< midline\n"
def kinds(r): return [(f["line"],f["kind"]) for f in r["findings"]]
def main():
 r=scan_text(CLEAN); check("clean_ok",r["ok"] and r["total"]==0,r)
 r=scan_text(MARKED); check("marked",kinds(r)==[(1,"CONFLICT_OPEN"),(3,"CONFLICT_SEP"),(5,"CONFLICT_CLOSE")],kinds(r))
 r=scan_text(DIFF3); check("diff3",kinds(r)==[(1,"CONFLICT_OPEN"),(2,"CONFLICT_BASE"),(4,"CONFLICT_SEP"),(6,"CONFLICT_CLOSE")],kinds(r))
 check("edge_missed",scan_text(EDGE)["findings"]==[])
 pick=handle_files([("a.py",MARKED),("b.py",CLEAN)])
 check("picker_multi",pick["total"]==3 and pick["counts"]["CONFLICT_OPEN"]==1 and [x["source"] for x in pick["results"]]==["a.py","b.py"],pick)
 # Simulated drop: same list shape/order as JS e.dataTransfer.files -> handleFiles
 dropped=handle_files([("c.py",DIFF3),("a.py",MARKED)])
 check("drop_multi_order",[x["source"] for x in dropped["results"]]==["c.py","a.py"] and dropped["total"]==7 and dropped["counts"]=={"CONFLICT_OPEN":2,"CONFLICT_BASE":1,"CONFLICT_SEP":2,"CONFLICT_CLOSE":2},dropped["counts"])
 check("drop_single_matches_picker",handle_files([("only.py",MARKED)])["findings"]==scan_text(MARKED,"only.py")["findings"])
 check("drop_empty_noop",handle_files([])["ok"] and handle_files([])["total"]==0)
 check("drop_clean_ok",handle_files([("x.py",CLEAN),("y.py",CLEAN)])["ok"])
 app=ROOT/"app"/"index.html"; check("app_exists",app.is_file(),app)
 if app.is_file():
  h=app.read_text(encoding="utf-8")
  check("doctype_title",h.lstrip().lower().startswith("<!doctype html") and "drop-conflict-scan" in h)
  bad=[n for n in ("http://","https://","<link","@import","fetch(","XMLHttpRequest","WebSocket","localStorage","sessionStorage") if n in h]
  check("no_external_network",bad==[],bad); check("no_script_src_img","<script src" not in h and "<img" not in h)
  scan_ok=all(s in h for s in ("scanText","kindOf","^<{7,}","^\\|{7,}","^>{7,}",SEP,"CONFLICT_OPEN","handleFiles","FileReader","readAsText",'type="file"','id="files"',"multiple",".files","file.name"))
  check("app_scan_file_logic",scan_ok,"")
  drop=['id="dropzone"',"Drop files here","handleDrop","wireDropzone",'addEventListener("drop"','addEventListener("dragover"','addEventListener("dragenter"','addEventListener("dragleave"',"e.dataTransfer.files","e.preventDefault()","drag-over","dataTransfer","dropEffect"]
  check("app_drag_drop_logic",[n for n in drop if n not in h]==[],[n for n in drop if n not in h])
  check("drop_reuses_handleFiles","handleFiles(files)" in h and "handleFiles(fileInput.files)" in h and h.count("handleFiles(")>=3,h.count("handleFiles("))
  check("dropzone_css","#dropzone" in h and ".drag-over" in h)
 goal=(ROOT/"GOAL.md").read_text(encoding="utf-8"); check("goal_checks","HivemindOS agent #632" in goal and "## Goal" in goal and "dropzone" in goal and "dataTransfer.files" in goal and "## Out of scope / untested" in goal)
 rd=(ROOT/"README.md").read_text(encoding="utf-8"); check("readme_checks","app/index.html" in rd and "## Untested parts" in rd and "python3 self_test.py" in rd and "Drag and drop" in rd and "dataTransfer.files" in rd and "not expanded" in rd)
 print(f"self_test: {len(FAIL)} failure(s)"); return 1 if FAIL else 0
if __name__=="__main__": sys.exit(main())
