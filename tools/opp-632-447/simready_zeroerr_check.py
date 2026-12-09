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

The two default modules share identical terms, so a single mention
cannot show both are indexed. By default module A needs
--min-mentions (1) distinct entries and module B one more (2).
An entry is a chunk of the dump (split on closing HTML tags,
newlines or quotes) containing all terms; repeating the terms
inside one entry counts once. Separator-free plain text falls
back to the minimum per-term count. Exact IDs keep threshold 1.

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
_ENTRY_SPLIT = re.compile(r"</[^>]+>|[\n\r\"]")


def normalize(text):
    t = _TAG.sub(" ", text or "")
    t = t.replace("_", " ").replace("-", " ")
    return re.sub(r"\s+", " ", t.lower())


def entry_mentions(text, terms):
    chunks = _ENTRY_SPLIT.split(text or "")
    norm_terms = [normalize(t) for t in terms]
    if len(chunks) <= 1:
        corpus = normalize(text)
        return min(corpus.count(t) for t in norm_terms) if norm_terms else 0
    count = 0
    for chunk in chunks:
        c = normalize(chunk)
        if all(t in c for t in norm_terms):
            count += 1
    return count


def check_text(text, module_ids=None, min_mentions=1):
    corpus = normalize(text)
    ids = [m.strip() for m in (module_ids or []) if m and m.strip()]
    modules = []
    if ids:
        specs = [(chr(65 + i) if i < 26 else str(i), mid, [mid]) for i, mid in enumerate(ids)]
    else:
        specs = [(m["key"], m["label"], m["terms"]) for m in DEFAULT_MODULES]
    for idx, (key, label, terms) in enumerate(specs):
        if ids:
            threshold = 1
            found = normalize(label) in corpus
            if not found:
                found = label.lower() in (text or "").lower()
            mentions = 1 if found else 0
        else:
            threshold = min_mentions + idx
            mentions = entry_mentions(text, terms)
            found = mentions >= threshold
        modules.append({"key": key, "module": label, "found": bool(found), "mentions": mentions, "threshold": threshold})
    return {"modules": modules, "all_found": all(m["found"] for m in modules), "any_found": any(m["found"] for m in modules)}


def fetch_url(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "opp-632-447-checker/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def _int_value(raw, flag):
    try:
        v = int(raw)
    except (TypeError, ValueError):
        raise ValueError(flag + " requires an integer >= 1")
    if v < 1:
        raise ValueError(flag + " requires an integer >= 1")
    return v


def parse_args(args):
    opts = {"json": False, "index_file": None, "url": None, "module_ids": [], "min_mentions": 1}
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            opts["json"] = True; i += 1
        elif a in ("--index-file", "--url", "--module-id", "--min-mentions"):
            if i + 1 >= len(args) or not args[i + 1].strip():
                raise ValueError(a + " requires a value")
            v = args[i + 1].strip()
            if a == "--index-file": opts["index_file"] = v
            elif a == "--url": opts["url"] = v
            elif a == "--module-id": opts["module_ids"].append(v)
            else: opts["min_mentions"] = _int_value(v, a)
            i += 2
        elif a.startswith("--index-file="):
            opts["index_file"] = a.split("=", 1)[1].strip() or (_ for _ in ()).throw(ValueError("--index-file requires a value")); i += 1
        elif a.startswith("--url="):
            opts["url"] = a.split("=", 1)[1].strip() or (_ for _ in ()).throw(ValueError("--url requires a value")); i += 1
        elif a.startswith("--module-id="):
            value = a.split("=", 1)[1].strip()
            if not value: raise ValueError("--module-id requires a value")
            opts["module_ids"].append(value); i += 1
        elif a.startswith("--min-mentions="):
            value = a.split("=", 1)[1].strip()
            if not value: raise ValueError("--min-mentions requires a value")
            opts["min_mentions"] = _int_value(value, "--min-mentions"); i += 1
        else:
            raise ValueError("unknown argument: " + a)
    return opts


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        o = parse_args(args)
    except ValueError as e:
        print("usage: simready_zeroerr_check.py [--json] [--index-file FILE | --url URL] [--module-id ID ...] [--min-mentions N]", file=sys.stderr)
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
    result = check_text(text, o["module_ids"] or None, o["min_mentions"])
    if o["json"]:
        print(json.dumps(result, indent=2))
    else:
        for m in result["modules"]:
            print("%s %s: %s (mentions %d/%d)" % (m["key"], m["module"], "INDEXED" if m["found"] else "NOT INDEXED", m["mentions"], m["threshold"]))
        print("all indexed: %s" % result["all_found"])
    return 0 if result["all_found"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
