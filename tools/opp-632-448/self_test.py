#!/usr/bin/env python3
"""Self-test for mass_check (no network, no args). UNTESTED as written."""
import io,json,re,sys,tempfile
from contextlib import redirect_stderr,redirect_stdout
from pathlib import Path
BASE=Path(__file__).resolve().parent; sys.path.insert(0,str(BASE))
import mass_check as c
FIX=json.loads((BASE/"fixtures.json").read_text(encoding="utf-8"))
def capture(argv,stdin=""):
 old=sys.stdin; sys.stdin=io.StringIO(stdin); out,err=io.StringIO(),io.StringIO()
 try:
  with redirect_stdout(out),redirect_stderr(err): code=c.main(argv)
 finally: sys.stdin=old
 return code,out.getvalue(),err.getvalue()
def t_clean_exit0():
 r=c.check_assets(c.parse_assets(json.dumps(FIX["clean"]),c.DEFAULT_RANGES),c.DEFAULT_RANGES)
 assert r["all_plausible"] and len(r["assets"])==3,r
 code,out,_=capture(["--json"],stdin=json.dumps({"assets":FIX["clean"]})); assert code==0 and json.loads(out)["all_plausible"],(code,out)
def t_flagged_exit1():
 r=c.check_assets(c.parse_assets(json.dumps(FIX["flagged"]),c.DEFAULT_RANGES),c.DEFAULT_RANGES)
 assert not r["all_plausible"] and [f["reason"] for f in r["flagged"]]==["below minimum","above maximum","above maximum"],r
 code,out,_=capture([],stdin=json.dumps(FIX["flagged"])); assert code==1 and "FLAGGED" in out,(code,out)
def t_text_and_units():
 a=c.parse_assets(FIX["text_snippet"],c.DEFAULT_RANGES); assert [x["mass_kg"] for x in a]==[0.12,800.0],a
 assert [x["plausible"] for x in c.check_assets(a,c.DEFAULT_RANGES)["assets"]]==[True,False]
 a=c.parse_assets(json.dumps([{"name":"Utility-Knife","class":"Utility-Knife","mass":1,"mass_unit":"lb"}]),c.DEFAULT_RANGES)
 assert abs(a[0]["mass_kg"]-0.45359237)<1e-6 and a[0]["class"]=="utility knife",a
def t_bad_inputs_exit2():
 bad=["","not json at all",json.dumps(FIX["unknown_class"]),json.dumps([{"name":"utility knife","class":"utility knife"}]),json.dumps([{"name":"utility knife","class":"utility knife","mass":"heavy"}]),json.dumps([{"name":"utility knife","class":"utility knife","mass":1,"mass_unit":"stone"}]),json.dumps({"nope":1}),"{"]
 for txt in bad:
  code,_,err=capture([],stdin=txt); assert code==2 and "error" in err,(txt,code,err)
 for argv in (["--bogus"],["--file",str(BASE/"nope.json")],["--report"],["--file","x","--dir","y"],["--dir"]):
  code,_,err=capture(argv); assert code==2,(argv,code,err)
 code,_,_=capture([]); assert code==2
def t_custom_config():
 cfg={k:{"min_kg":v["min_kg"],"max_kg":v["max_kg"],"aliases":[]} for k,v in c.DEFAULT_RANGES.items()}; cfg["utility knife"]={"min_kg":0.05,"max_kg":0.2,"aliases":[]}
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/"r.json"; p.write_text(json.dumps(cfg))
  code,out,_=capture(["--config",str(p),"--json"],stdin=json.dumps(FIX["clean"])); assert code==0,(code,out)
  bad=Path(d)/"bad.json"; bad.write_text(json.dumps({"x":{"min_kg":9,"max_kg":1}}))
  code,_,_=capture(["--config",str(bad)],stdin=json.dumps(FIX["clean"])); assert code==2
def t_report_generation():
 clean_r=c.check_assets(c.parse_assets(json.dumps(FIX["clean"]),c.DEFAULT_RANGES),c.DEFAULT_RANGES); md=c.build_report(clean_r,c.DEFAULT_RANGES)
 assert "- Total assets checked: 3" in md and "- Clean (plausible): 3" in md and "No flagged assets." in md,md
 assert "| utility knife | 0.02 | 1 |" in md,md
 flagged_r=c.check_assets(c.parse_assets(json.dumps(FIX["flagged"]),c.DEFAULT_RANGES),c.DEFAULT_RANGES); md=c.build_report(flagged_r,c.DEFAULT_RANGES)
 assert "- Flagged (outside plausible range): 3" in md and "| 900 | 5 | 200 | above maximum |" in md,md
 fake={"assets":[{"name":"mystery","class":"mystery object","mass_kg":10,"min_kg":None,"max_kg":None,"plausible":None,"status":"unknown","reason":"unknown asset class"}],"all_plausible":False}
 md=c.build_report(fake,c.DEFAULT_RANGES); assert "- Unknown (unrecognised class): 1" in md and "mystery object" in md,md
 with tempfile.TemporaryDirectory() as d:
  rp=Path(d)/"report.md"; code,out,_=capture(["--report",str(rp)],stdin=json.dumps(FIX["clean"])); assert code==0 and rp.read_text()==c.build_report(clean_r,c.DEFAULT_RANGES)
  rp2=Path(d)/"r2.md"; code,out,_=capture(["--json","--report=%s"%rp2],stdin=json.dumps(FIX["flagged"])); assert code==1 and rp2.exists()
  rp4=Path(d)/"r4.md"; code,_,_=capture(["--report",str(rp4)],stdin=json.dumps(FIX["unknown_class"])); assert code==2 and not rp4.exists()
  code,_,_=capture(["--report",str(Path(d)/"nope"/"r.md")],stdin=json.dumps(FIX["clean"])); assert code==2
def _write(p,text): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding="utf-8")
def _make_tree(d):
 root=Path(d); _write(root/"clean.json",json.dumps(FIX["clean"])); _write(root/"sub"/"flagged.txt",FIX["text_snippet"]); _write(root/"sub"/"deep"/"utility-knife.usda","#USDA\nphysics:mass = 5\n"); _write(root/"ignore.md","utility knife physics:mass = 999\n"); return root
def t_dir_scan():
 with tempfile.TemporaryDirectory() as d:
  root=_make_tree(d); res=c.scan_directory(str(root),c.DEFAULT_RANGES)
  assert res["counts"]=={"clean":4,"flagged":2,"unknown":0},res["counts"]
  assert [f["path"] for f in res["files"]]==["clean.json",str(Path("sub")/"deep"/"utility-knife.usda"),str(Path("sub")/"flagged.txt")],res["files"]
  by_src={}
  for a in res["assets"]: by_src.setdefault(a["source"],[]).append(a)
  deep=by_src[str(Path("sub")/"deep"/"utility-knife.usda")][0]; assert deep["class"]=="utility knife" and not deep["plausible"],deep
  assert res["all_plausible"] is False and len(res["flagged"])==2
  code,out,_=capture(["--dir",str(root),"--json"]); assert code==1,(code,out)  # flagged -> 1
  data=json.loads(out); assert data["counts"]=={"clean":4,"flagged":2,"unknown":0} and data["dir"]==str(root),data.get("counts")
  code,out,_=capture(["--dir=%s"%root]); assert code==1 and "clean: 4 flagged: 2 unknown: 0" in out and "all plausible: False" in out,(code,out)
  md=c.build_report(data,c.DEFAULT_RANGES); assert "## Files scanned" in md and "clean.json" in md and "- Clean (plausible): 4" in md,md
  with tempfile.TemporaryDirectory() as d2:
   r2=Path(d2); _write(r2/"a.json",json.dumps(FIX["clean"])); _write(r2/"b.txt","utility knife physics:mass = 0.1 kg\n")
   code,out,_=capture(["--dir",str(r2)]); assert code==0 and "clean: 4 flagged: 0 unknown: 0" in out and "all plausible: True" in out,(code,out)
   rp=r2/"out.md"; code,_,_=capture(["--dir",str(root),"--report",str(rp)]); assert code==1 and "## Files scanned" in rp.read_text()
def t_dir_unknown_and_bad():
 with tempfile.TemporaryDirectory() as d:
  root=Path(d); _write(root/"good.json",json.dumps(FIX["clean"][:1])); _write(root/"broken.json","{not json"); _write(root/"mystery.txt","physics:mass = 3 kg\n")
  res=c.scan_directory(str(root),c.DEFAULT_RANGES)
  assert res["counts"]=={"clean":1,"flagged":0,"unknown":2},res["counts"]  # mystery.txt: filename gives no class
  code,out,_=capture(["--dir",str(root),"--json"]); assert code==2,(code,out)  # no flagged, unknowns -> 2
  assert json.loads(out)["counts"]["unknown"]==2
  code,_,err=capture(["--dir",str(root/"missing")]); assert code==2 and "error" in err,(code,err)
  code,_,err=capture(["--dir",str(root/"good.json")]); assert code==2,(code,err)  # a file, not a dir
  empty=root/"empty"; empty.mkdir(); _write(empty/"x.md","nothing\n")
  code,_,err=capture(["--dir",str(empty)]); assert code==2,(code,err)
  only=root/"onlybad"; _write(only/"broken.json","{")
  code,_,err=capture(["--dir",str(only)]); assert code==2 and "no usable assets" in err,(code,err)
def t_docs_and_ranges():
 text=(BASE/"README.md").read_text(encoding="utf-8"); assert "UNTESTED" in text
 for tok in ("mass_check.py","--file","--config","--json","--report","--dir","self_test.py","discussions/3","air hose reel","utility knife","storage shelf","app/index.html",".usda",".usdb"):
  assert tok in text,tok
 for cls in ("air hose reel","utility knife","storage shelf"):
  s=c.DEFAULT_RANGES[cls]; assert 0<=s["min_kg"]<=s["max_kg"]
 assert FIX["clean"][1]["mass_kg"]==0.12 and FIX["flagged"][2]["mass_kg"]==900
def t_app_page():
 page=BASE/"app"/"index.html"; assert page.exists(),page; html=page.read_text(encoding="utf-8"); low=html.lower()
 assert "<script src" not in low and "<link" not in low
 assert not re.search(r"\bsrc\s*=",low) and not re.search(r"\bhref\s*=",low)
 for tok in ("http://","https://","fetch(","xmlhttprequest","websocket","import("): assert tok not in low,tok
 compact=re.sub(r"[^a-z0-9]","",low)
 for field,val in {"airhosereelmin":3,"airhosereelmax":50,"utilityknifemin":0.02,"utilityknifemax":1,"storageshelfmin":5,"storageshelfmax":200}.items():
  assert field in compact,field
  assert re.search(r'id="%s"[^>]*value="%s"'%(field,re.escape(str(val))),low) or re.search(r'id="%s"[^>]*value="%s"'%(field,re.escape("%g"%val)),low),(field,val)
 for tok in ("air hose reel","utility knife","storage shelf","normalize","resolveclass","parseassets","parsejsonassets","parsetextassets","checkassets","mass_kg","physics:mass","0.45359237","flagged","clean","unknown","jsonstyle","all_plausible"):
  assert tok in low,tok
TESTS=[t_clean_exit0,t_flagged_exit1,t_text_and_units,t_bad_inputs_exit2,t_custom_config,t_report_generation,t_dir_scan,t_dir_unknown_and_bad,t_docs_and_ranges,t_app_page]
def main():
 failed=0
 for t in TESTS:
  try: t(); print("PASS "+t.__name__.replace("t_","",1))
  except Exception as exc: failed+=1; print("FAIL %s: %r"%(t.__name__,exc))
 print("self_test: %d check(s), %d failed"%(len(TESTS),failed)); return 0 if failed==0 else 1
if __name__=="__main__": raise SystemExit(main())
