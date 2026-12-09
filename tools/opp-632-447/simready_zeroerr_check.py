#!/usr/bin/env python3
"""Check whether ZeroErr eRob110I V6 modules are in a search index.

Offline-first, stdlib only. Input is an index/search dump (HTML, JSON
or plain text) from a file (--index-file) or a fetched --url. No
assumed SimReady Central API endpoint is hard-coded as truth: pass
--url for the real search/index URL once confirmed.

Modules (from the ask: two ZeroErr eRob110I V6 joint modules in
PR #41, discussion on the SimReady Central Space):
  A: terms zeroerr + erob110i + v6
  B: terms zeroerr + erob110i + v6 (second PR #41 module)
With --module-id ID (repeatable) exact IDs replace term matching.
Exact IDs for PR #41 could not be confirmed from this folder.

Exit 0 = all found, 1 = any missing, 2 = usage/fetch error.
UNTESTED until host self-test passes; see README.md.
"""
import json
import re
import sys
import urllib.request

DEFAULT_MODULES = [
    {"key": "A", "label": "ZeroErr eRob110I V6 joint module (PR #41, first)", "terms": ["zeroerr", "erob110i", "v6"]},
    {"key": "B", "label": "ZeroErr eRob110I V6 joint module (PR #41, second)", "terms": ["zeroerr", "erob110i", "v6"]},
]
_TAG = re.compile(r"<[^>]+>")


def normalize(text):
    t = _TAG.sub(" ", text or "")
    t = t.replace("_", " ").replace("-", " ")
    return re.sub(r"\s+", " ", t.lower())


def check_text(text, module_ids=None):
    corpus = normalize(text)
    ids = [m.strip() for m in (module_ids or []) if m and m.strip()]
    modules = []
    if ids:
        specs = [(chr(65 + i) if i < 26 else str(i), mid, [mid]) for i, mid in enumerate(ids)]
    else:
        specs = [(m["key"], m["label"], m["terms"]) for m in DEFAULT_MODULES]
    for key, label, terms in specs:
        if ids:
            found = normalize(label) in corpus
            # exact id may be hyphenated in index; also try raw token
            if not found:
                found = label.lower() in (text or "").lower()
        else:
            found = all(normalize(t) in corpus for t in terms)
        modules.append({"key": key, "module": label, "found": bool(found)})
    return {"modules": modules, "all_found": all(m["found"] for m in modules), "any_found": any(m["found"] for m in modules)}


def fetch_url(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "opp-632-447-checker/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def parse_args(args):
    opts = {"json": False, "index_file": None, "url": None, "module_ids": []}
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            opts["json"] = True; i += 1
        elif a in ("--index-file", "--url", "--module-id"):
            if i + 1 >= len(args) or not args[i + 1].strip():
                raise ValueError(a + " requires a value")
            v = args[i + 1].strip()
            if a == "--index-file": opts["index_file"] = v
            elif a == "--url": opts["url"] = v
            else: opts["module_ids"].append(v)
            i += 2
        elif a.startswith("--index-file="):
            opts["index_file"] = a.split("=", 1)[1].strip() or (_ for _ in ()).throw(ValueError("--index-file requires a value")); i += 1
        elif a.startswith("--url="):
            opts["url"] = a.split("=", 1)[1].strip() or (_ for _ in ()).throw(ValueError("--url requires a value")); i += 1
        elif a.startswith("--module-id="):
            v = a.split("=", 1)[1].strip()
            if not v: raise ValueError("--module-id requires a value")
            opts["module_ids"].append(v); i += 1
        else:
            raise ValueError("unknown argument: " + a)
    return opts


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        o = parse_args(args)
    except ValueError as e:
        print("usage: simready_zeroerr_check.py [--json] [--index-file FILE | --url URL] [--module-id ID ...]", file=sys.stderr)
        print("error: " + str(e), file=sys.stderr); return 2
    if o["index_file"] and o["url"]:
        print("usage: choose only one of --index-file / --url", file=sys.stderr); return 2
    try:
        if o["index_file"]:
            with open(o["index_file"], encoding="utf-8", errors="replace") as f: text = f.read()
        elif o["url"]:
            text = fetch_url(o["url"])
        else:
            text = sys.stdin.read()
            if not text.strip(): raise ValueError("no index input: pass --index-file FILE, --url URL, or pipe index text on stdin")
    except OSError as e:
        print("error: cannot read/fetch index: %s" % e, file=sys.stderr); return 2
    except ValueError as e:
        print("error: %s" % e, file=sys.stderr); return 2
    result = check_text(text, o["module_ids"] or None)
    if o["json"]:
        print(json.dumps(result, indent=2))
    else:
        for m in result["modules"]:
            print("%s %s: %s" % (m["key"], m["module"], "INDEXED" if m["found"] else "NOT INDEXED"))
        print("all indexed: %s" % result["all_found"])
    return 0 if result["all_found"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
