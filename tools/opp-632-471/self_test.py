#!/usr/bin/env python3
"""Self-test for opp-632-471. Stdlib only, offline. Checks turn/span
anchors and links in index.html, including against its embedded JSON
fixture. Exits 0 only if every check passes."""
import json, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + str(detail)) if (detail and not cond) else ""))
    if not cond: FAILED.append(name)

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []            # (id) in document order
        self.stack = []          # ids of open elements (or None)
        self.links = {}          # enclosing turn/span id -> [href targets]
        self.all_hrefs = []
        self.titles = []
        self._in_title = False
        self.roles = {}          # turn id -> data-role
        self.in_fixture = False
        self.fixture_text = ""
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        eid = a.get("id")
        if eid: self.ids.append(eid)
        self.stack.append(eid)
        if tag == "title": self._in_title = True
        if tag == "script" and eid == "conversation-fixture": self.in_fixture = True
        if eid and eid.startswith("turn-"): self.roles[eid] = a.get("data-role", "")
        if tag == "a" and a.get("href", "").startswith("#"):
            target = a["href"][1:]
            self.all_hrefs.append(target)
            for open_id in reversed(self.stack):
                if open_id and (open_id.startswith("turn-") or open_id.startswith("span-")):
                    self.links.setdefault(open_id, []).append(target)
                    break
    def handle_endtag(self, tag):
        if tag == "title": self._in_title = False
        if tag == "script": self.in_fixture = False
        if self.stack: self.stack.pop()
    def handle_data(self, data):
        if self._in_title: self.titles.append(data)
        if self.in_fixture: self.fixture_text += data

def main():
    path = os.path.join(HERE, "index.html")
    check("index_exists", os.path.isfile(path))
    if not os.path.isfile(path):
        print("self_test: %d failure(s)" % len(FAILED)); return 1
    html = open(path, encoding="utf-8").read()
    check("no_network_refs", "http://" not in html.replace("https://github.com/jaegertracing/jaeger-ui/issues/4936", "") and "<script src=" not in html and "<link" not in html)
    p = P(); p.feed(html)
    check("title_mentions_4936", any("4936" in t for t in p.titles), p.titles)
    check("ids_unique", len(p.ids) == len(set(p.ids)), p.ids)
    try:
        fx = json.loads(p.fixture_text)
        check("fixture_parses", True)
    except Exception as e:
        fx = {}; check("fixture_parses", False, e)
    turns = [i for i in p.ids if i.startswith("turn-")]
    spans = [i for i in p.ids if i.startswith("span-")]
    check("turns_sequential", turns == ["turn-%d" % n for n in range(1, len(turns) + 1)] and len(turns) == 5, turns)
    check("spans_sequential", spans == ["span-root"] + ["span-%d" % n for n in range(1, 4)] and len(spans) == 4, spans)
    check("turns_match_fixture", turns == [t["id"] for t in fx.get("turns", [])])
    check("spans_match_fixture", spans == [s["id"] for s in fx.get("spans", [])])
    expected_roles = ["system", "user", "assistant", "tool", "assistant"]
    check("turn_roles", [p.roles.get(t) for t in turns] == expected_roles, p.roles)
    check("fixture_roles", [t.get("role") for t in fx.get("turns", [])] == expected_roles)
    idset = set(p.ids)
    dangling = [h for h in p.all_hrefs if h not in idset]
    check("no_dangling_anchors", dangling == [], dangling)
    # Bidirectional turn <-> span links, DOM and fixture must agree.
    for t in fx.get("turns", []):
        dom = p.links.get(t["id"], [])
        check("dom_turn_links_%s" % t["id"], dom == t.get("spanIds", []), (dom, t.get("spanIds")))
        for sid in t.get("spanIds", []):
            check("span_backlink_%s_to_%s" % (sid, t["id"]), t["id"] in p.links.get(sid, []), p.links.get(sid))
    for s in fx.get("spans", []):
        dom = p.links.get(s["id"], [])
        check("dom_span_links_%s" % s["id"], dom == s.get("turnIds", []), (dom, s.get("turnIds")))
    # Bidirectionality purely from fixture data.
    fwd = {(t["id"], sid) for t in fx.get("turns", []) for sid in t.get("spanIds", [])}
    back = {(tid, s["id"]) for s in fx.get("spans", []) for tid in s.get("turnIds", [])}
    check("fixture_bidirectional", fwd == back, (fwd ^ back))
    check("fixture_issue_ref", fx.get("issue") == "jaegertracing/jaeger-ui#4936", fx.get("issue"))
    check("shared_tool_span", [t["id"] for t in fx.get("turns", []) if "span-2" in t.get("spanIds", [])] == ["turn-3", "turn-4"])
    check("noscript_equivalent_anchors", html.count("href=\"#turn-") >= 5 and html.count("href=\"#span-") >= 5)
    print("self_test: %d failure(s)" % len(FAILED))
    return 1 if FAILED else 0

if __name__ == "__main__":
    raise SystemExit(main())
