#!/usr/bin/env python3
"""Flag implausible authored physics:mass for three SimReady asset classes.
Offline, stdlib only. Input: --file/--stdin JSON assets or physics:mass text,
or --dir DIR recursively scanning .json/.usda/.usdb/.txt files.
Defaults (editable via --config): air hose reel 3-50, utility knife 0.02-1.0,
storage shelf 5-200 kg. Wide first-pass bands, NOT confirmed measurements.
Exit 0=all plausible, 1=any flagged, 2=bad input/usage/missing dir.
UNTESTED until host self-test passes (SELFTEST_OUTPUT.md).
"""
import json, os, re, sys
DEFAULT_RANGES={"air hose reel":{"min_kg":3.0,"max_kg":50.0,"aliases":["air hose reel","hose reel"]},"utility knife":{"min_kg":0.02,"max_kg":1.0,"aliases":["utility knife"]},"storage shelf":{"min_kg":5.0,"max_kg":200.0,"aliases":["storage shelf","shelf"]}}
_UNIT_TO_KG={"kg":1.0,"kilogram":1.0,"kilograms":1.0,"g":0.001,"gram":0.001,"grams":0.001,"lb":0.45359237,"lbs":0.45359237,"pound":0.45359237,"pounds":0.45359237}
_DIR_EXTS={".json",".usda",".usdb",".txt"}
def normalize(s):
 return re.sub(r"\s+"," ",str(s or "").strip().lower().replace("_"," ").replace("-"," "))
def resolve_class(raw,ranges):
 n=normalize(raw)
 if not n: raise ValueError("asset missing class/name")
 for canon,spec in ranges.items():
  if n==normalize(canon) or n in [normalize(a) for a in spec.get("aliases",[])]: return canon
 for canon,spec in ranges.items():
  names=[normalize(canon)]+[normalize(a) for a in spec.get("aliases",[])]
  if any(name and name in n for name in names): return canon
 raise ValueError("unknown asset class %r (known: %s)"%(raw,", ".join(sorted(ranges))))
def to_kg(value,unit):
 if not isinstance(value,(int,float)) or isinstance(value,bool): raise ValueError("mass value must be a number, got %r"%(value,))
 u=normalize(unit or "kg")
 if u not in _UNIT_TO_KG: raise ValueError("unknown mass unit %r"%(unit,))
 return float(value)*_UNIT_TO_KG[u]
def _extract_mass(obj):
 if not isinstance(obj,dict): return None
 for key in ("physics:mass","mass_kg","massKg","authored_mass","mass"):
  if key in obj and obj[key] is not None:
   v=obj[key]
   if isinstance(v,dict):
    num=v.get("value",v.get("mass"))
    if num is None: raise ValueError("mass object %r has no numeric value"%(v,))
    return to_kg(num,v.get("unit",obj.get("mass_unit","kg")))
   unit=obj.get("mass_unit",obj.get("unit"))
   return to_kg(v,unit or "kg")
 return None
def parse_json_assets(data,ranges,context=""):
 items=data
 if isinstance(data,dict) and isinstance(data.get("assets"),list): items=data["assets"]
 if not isinstance(items,list): raise ValueError("JSON input must be a list or an object with an 'assets' list")
 assets=[]
 for i,item in enumerate(items):
  if not isinstance(item,dict): raise ValueError("asset %d is not an object"%i)
  raw=item.get("class") or item.get("asset_class") or item.get("asset_type") or item.get("name") or item.get("id") or context
  canon=resolve_class(raw,ranges); kg=_extract_mass(item)
  if kg is None: raise ValueError("asset %d (%s) has no mass"%(i,raw))
  assets.append({"name":str(item.get("name") or raw),"class":canon,"mass_kg":round(kg,6)})
 return assets
_PAT=re.compile(r"physics:mass\b[^\n=]*=?\s*(-?\d+(?:\.\d+)?(?:e[+-]?\d+)?)\s*(kg|kilograms?|g|grams?|lbs?|pounds?)?",re.I)
def parse_text_assets(text,ranges,context=""):
 assets=[]
 for line in text.splitlines():
  m=_PAT.search(line)
  if not m: continue
  try: canon=resolve_class(line,ranges)
  except ValueError:
   if not context: raise
   canon=resolve_class(context+" "+line,ranges)
  assets.append({"name":line.strip()[:80] or context,"class":canon,"mass_kg":round(to_kg(float(m.group(1)),m.group(2) or "kg"),6)})
 return assets
def parse_assets(text,ranges,context=""):
 s=(text or "").strip()
 if not s: raise ValueError("no input")
 if s[0] in "[{":
  try: data=json.loads(s)
  except json.JSONDecodeError as e: raise ValueError("invalid JSON input: %s"%e)
  return parse_json_assets(data,ranges,context)
 return parse_text_assets(s,ranges,context)
def check_assets(assets,ranges):
 rows=[]
 for a in assets:
  spec=ranges[a["class"]]; lo,hi=float(spec["min_kg"]),float(spec["max_kg"]); ok=lo<=a["mass_kg"]<=hi
  rows.append(dict(a,min_kg=lo,max_kg=hi,plausible=ok,reason="ok" if ok else ("below minimum" if a["mass_kg"]<lo else "above maximum")))
 return {"assets":rows,"flagged":[r for r in rows if not r["plausible"]],"all_plausible":all(r["plausible"] for r in rows)}
def validate_ranges(ranges):
 if not isinstance(ranges,dict) or not ranges: raise ValueError("config must be a non-empty object of class ranges")
 for canon,spec in ranges.items():
  if not isinstance(spec,dict): raise ValueError("range for %r must be an object"%canon)
  lo,hi=spec.get("min_kg"),spec.get("max_kg")
  if not isinstance(lo,(int,float)) or not isinstance(hi,(int,float)) or isinstance(lo,bool) or isinstance(hi,bool) or lo<0 or hi<lo: raise ValueError("range for %r needs 0 <= min_kg <= max_kg"%canon)
 return ranges
def _md_cell(v): return str(v).replace("\\","/").replace("|","\\|").replace("\n"," ").strip()
def _row_status(row):
 return "unknown" if row.get("status")=="unknown" or row.get("plausible") is None else ("clean" if row.get("plausible") else "flagged")
def _counts(result):
 rows=list(result.get("assets") or []); c={"clean":0,"flagged":0,"unknown":0}
 for r in rows: c[_row_status(r)]+=1
 return c
def build_report(result,ranges):
 rows=list(result.get("assets") or []); counts=result.get("counts") or _counts(result)
 clean=[r for r in rows if _row_status(r)=="clean"]; flagged=[r for r in rows if _row_status(r)=="flagged"]; unknown=[r for r in rows if _row_status(r)=="unknown"]
 all_plausible=bool(result.get("all_plausible",not flagged and not unknown))
 L=["# physics:mass plausibility report","","Generated by `mass_check.py --report` from the same check results (offline, stdlib only).","","## Summary","","- Total assets checked: %d"%len(rows),"- Clean (plausible): %d"%counts.get("clean",len(clean)),"- Flagged (outside plausible range): %d"%counts.get("flagged",len(flagged)),"- Unknown (unrecognised class): %d"%counts.get("unknown",len(unknown)),"- All plausible: %s"%all_plausible]
 if result.get("dir"):
  L+=['',"- Directory scanned: %s"%_md_cell(result.get("dir")),"- Files scanned: %d"%len(result.get("files") or [])]
 L+=["","## Plausible ranges","","| class | min_kg | max_kg |","|---|---|---|"]
 for canon in sorted(ranges): L.append("| %s | %g | %g |"%(_md_cell(canon),float(ranges[canon]["min_kg"]),float(ranges[canon]["max_kg"])))
 L+=["","## Flagged assets",""]
 if flagged:
  L+=["| name | class | mass_kg | min_kg | max_kg | reason |","|---|---|---|---|---|---|"]
  for r in flagged: L.append("| %s | %s | %g | %g | %g | %s |"%(_md_cell(r.get("name","")),_md_cell(r.get("class","")),float(r.get("mass_kg",0) or 0),float(r.get("min_kg",0) or 0),float(r.get("max_kg",0) or 0),_md_cell(r.get("reason",""))))
 else: L.append("No flagged assets.")
 L.append("")
 if result.get("files"):
  L+=["## Files scanned","","| file | clean | flagged | unknown |","|---|---|---|---|"]
  for f in result["files"]: L.append("| %s | %d | %d | %d |"%(_md_cell(f.get("path","")),f.get("clean",0),f.get("flagged",0),f.get("unknown",0)))
  L.append("")
 if unknown:
  L+=["## Unknown assets","","| name | class | mass_kg | reason |","|---|---|---|---|"]
  for r in unknown: L.append("| %s | %s | %g | %s |"%(_md_cell(r.get("name","")),_md_cell(r.get("class","")),float(r.get("mass_kg",0) or 0),_md_cell(r.get("reason","unknown asset class"))))
  L.append("")
 return "\n".join(L)
def write_report(path,result,ranges):
 text=build_report(result,ranges)
 with open(path,"w",encoding="utf-8") as f: f.write(text)
 return text
def scan_directory(dirpath,ranges):
 if not dirpath or not os.path.isdir(dirpath): raise ValueError("--dir requires an existing directory: %r"%(dirpath,))
 files=[]
 for root,dirs,filenames in os.walk(dirpath):
  dirs.sort()
  for fn in sorted(filenames):
   if os.path.splitext(fn)[1].lower() in _DIR_EXTS: files.append(os.path.join(root,fn))
 files.sort()
 if not files: raise ValueError("no .json/.usda/.usdb/.txt files found under %r"%dirpath)
 all_rows=[]; file_summ=[]
 for path in files:
  rel=os.path.relpath(path,dirpath)
  context=os.path.splitext(os.path.basename(path))[0]
  try:
   with open(path,encoding="utf-8",errors="replace") as f: text=f.read()
   assets=parse_assets(text,ranges,context=context)
   if not assets: raise ValueError("no assets with physics:mass found")
   rows=check_assets(assets,ranges)["assets"]
  except (ValueError,OSError) as e:
   rows=[{"name":context,"class":context,"mass_kg":None,"min_kg":None,"max_kg":None,"plausible":None,"status":"unknown","reason":str(e)}]
  for r in rows: r["source"]=rel
  all_rows.extend(rows)
  c={"clean":0,"flagged":0,"unknown":0}
  for r in rows: c[_row_status(r)]+=1
  file_summ.append(dict(path=rel,**c))
 counts={"clean":0,"flagged":0,"unknown":0}
 for r in all_rows: counts[_row_status(r)]+=1
 flagged=[r for r in all_rows if _row_status(r)=="flagged"]
 result={"dir":dirpath,"files":file_summ,"assets":all_rows,"flagged":flagged,"counts":counts,"all_plausible":counts["flagged"]==0 and counts["unknown"]==0}
 return result
def parse_args(args):
 o={"json":False,"file":None,"config":None,"report":None,"dir":None}; i=0
 while i<len(args):
  a=args[i]
  if a=="--json": o["json"]=True; i+=1
  elif a in ("--file","--config","--report","--dir"):
   if i+1>=len(args) or not args[i+1].strip(): raise ValueError(a+" requires a value")
   o[a[2:]]=args[i+1].strip(); i+=2
  elif a.startswith(("--file=","--config=","--report=","--dir=")):
   k,v=a[2:].split("=",1)
   if not v.strip(): raise ValueError("--"+k+" requires a value")
   o[k]=v.strip(); i+=1
  else: raise ValueError("unknown argument: "+a)
 if o["file"] and o["dir"]: raise ValueError("--file and --dir cannot be used together")
 return o
def main(argv=None):
 args=list(sys.argv[1:] if argv is None else argv)
 try:
  o=parse_args(args); ranges=DEFAULT_RANGES
  if o["config"]:
   with open(o["config"],encoding="utf-8") as f: ranges=validate_ranges(json.load(f))
  if o.get("dir"):
   result=scan_directory(o["dir"],ranges)
   if result["counts"]["clean"]==0 and result["counts"]["flagged"]==0: raise ValueError("no usable assets found under --dir %r"%o["dir"])
  else:
   if o["file"]:
    with open(o["file"],encoding="utf-8",errors="replace") as f: text=f.read()
   else:
    text=sys.stdin.read()
    if not text.strip(): raise ValueError("no input: pass --file FILE, --dir DIR or pipe assets on stdin")
   assets=parse_assets(text,ranges)
   if not assets: raise ValueError("no assets with physics:mass found in input")
   result=check_assets(assets,ranges); result["counts"]=_counts(result)
  if o.get("report"): write_report(o["report"],result,ranges)
 except (ValueError,OSError) as e:
  print("usage: mass_check.py [--json] [--file FILE] [--dir DIR] [--config RANGES.json] [--report REPORT.md]",file=sys.stderr); print("error: %s"%e,file=sys.stderr); return 2
 if o["json"]: print(json.dumps(result,indent=2))
 else:
  for r in result["assets"]:
   src=("["+r["source"]+"] ") if r.get("source") else ""
   if _row_status(r)=="unknown": print("%s%s (%s): UNKNOWN - %s"%(src,r["name"],r.get("class",""),r.get("reason","")))
   else: print("%s%s (%s): mass %g kg, plausible %g-%g kg: %s"%(src,r["name"],r["class"],r["mass_kg"],r["min_kg"],r["max_kg"],"OK" if r["plausible"] else "FLAGGED - "+r["reason"]))
  if result.get("files"): print("files scanned: %d"%len(result["files"]))
  print("clean: %d flagged: %d unknown: %d"%(result["counts"]["clean"],result["counts"]["flagged"],result["counts"]["unknown"]))
  print("all plausible: %s"%result["all_plausible"])
 if result["counts"]["flagged"]: return 1
 return 0 if result["all_plausible"] else 2
if __name__=="__main__": raise SystemExit(main())
