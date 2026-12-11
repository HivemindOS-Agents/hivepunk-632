#!/usr/bin/env python3
"""Self-test for opp-632-471. Stdlib only, offline. Checks turn/span
anchors and links in index.html for BOTH conversations, including
against its embedded JSON fixture and the conversation-2 tool-error +
retry spans. Exits 0 only if every check passes."""
import json, os, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + str(detail)) if (detail and not cond) else ""))
    if not cond: FAILED.append(name)

def is_turn(i): return i is not None and "turn-" in i
def is_span(i): return i is not None and "span-" in i and not is_turn(i)

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.stack = []
        self.links = {}
        self.all_hrefs = []
        self.titles = []
        self._in_title = False
        self.roles = {}
        self.attrs = {}          # id -> attrs dict
        self.in_fixture = False
        self.fixture_text = ""
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        eid = a.get("id")
        if eid:
            self.ids.append(eid); self.attrs[eid] = a
        self.stack.append(eid)
        if tag == "title": self._in_title = True
        if tag == "script" and eid == "conversation-fixture": self.in_fixture = True
        if is_turn(eid): self.roles[eid] = a.get("data-role", "")
        if tag == "a" and a.get("href", "").startswith("#"):
            target = a["href"][1:]
            self.all_hrefs.append(target)
            for open_id in reversed(self.stack):
                if is_turn(open_id) or is_span(open_id):
                    self.links.setdefault(open_id, []).append(target); break
    def handle_endtag(self, tag):
        if tag == "title": self._in_title = False
        if tag == "script": self.in_fixture = False
        if self.stack: self.stack.pop()
    def handle_data(self, data):
        if self._in_title: self.titles.append(data)
        if self.in_fixture: self.fixture_text += data

def check_conversation(p, conv):
    cid = conv.get("id", "?")
    for t in conv.get("turns", []):
        dom = p.links.get(t["id"], [])
        check("dom_turn_links_%s" % t["id"], dom == t.get("spanIds", []), (dom, t.get("spanIds")))
        check("dom_turn_data_span_ids_%s" % t["id"], p.attrs.get(t["id"], {}).get("data-span-ids", "").split(",") == t.get("spanIds", []), p.attrs.get(t["id"]))
        for sid in t.get("spanIds", []):
            check("span_backlink_%s_to_%s" % (sid, t["id"]), t["id"] in p.links.get(sid, []), p.links.get(sid))
    for s in conv.get("spans", []):
        dom = p.links.get(s["id"], [])
        check("dom_span_links_%s" % s["id"], dom == s.get("turnIds", []), (dom, s.get("turnIds")))
        check("dom_span_data_turn_ids_%s" % s["id"], p.attrs.get(s["id"], {}).get("data-turn-ids", "").split(",") == s.get("turnIds", []), p.attrs.get(s["id"]))
        if s.get("operation"):
            check("dom_span_operation_%s" % s["id"], p.attrs.get(s["id"], {}).get("data-operation") == s["operation"], p.attrs.get(s["id"]))
    fwd = {(t["id"], sid) for t in conv.get("turns", []) for sid in t.get("spanIds", [])}
    back = {(tid, s["id"]) for s in conv.get("spans", []) for tid in s.get("turnIds", [])}
    check("fixture_bidirectional_%s" % cid, fwd == back, fwd ^ back)
    check("no_cross_conversation_links_%s" % cid, all((a.startswith("c2-") == b.startswith("c2-")) for a, b in fwd), fwd)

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
        fx = json.loads(p.fixture_text); check("fixture_parses", True)
    except Exception as e:
        fx = {}; check("fixture_parses", False, e)
    check("fixture_issue_ref", fx.get("issue") == "jaegertracing/jaeger-ui#4936", fx.get("issue"))
    convs = fx.get("conversations", [])
    check("fixture_two_conversations", [c.get("id") for c in convs] == ["conversation-1", "conversation-2"], [c.get("id") for c in convs])
    if len(convs) != 2:
        convs = [{}, {}]
    c1, c2 = convs[0], convs[1]
    # Top-level fields still mirror conversation 1 (backwards compatibility).
    check("toplevel_mirrors_conv1_turns", fx.get("turns") == c1.get("turns"))
    check("toplevel_mirrors_conv1_spans", fx.get("spans") == c1.get("spans"))
    # Conversation 1 (original, unchanged expectations).
    t1 = [i for i in p.ids if i.startswith("turn-")]
    s1 = [i for i in p.ids if i.startswith("span-")]
    check("conv1_turns_sequential", t1 == ["turn-%d" % n for n in range(1, 6)], t1)
    check("conv1_spans_sequential", s1 == ["span-root", "span-1", "span-2", "span-3"], s1)
    check("conv1_turns_match_fixture", t1 == [t["id"] for t in c1.get("turns", [])])
    check("conv1_spans_match_fixture", s1 == [s["id"] for s in c1.get("spans", [])])
    roles1 = ["system", "user", "assistant", "tool", "assistant"]
    check("conv1_turn_roles", [p.roles.get(t) for t in t1] == roles1, p.roles)
    check("conv1_fixture_roles", [t.get("role") for t in c1.get("turns", [])] == roles1)
    check("shared_tool_span", [t["id"] for t in c1.get("turns", []) if "span-2" in t.get("spanIds", [])] == ["turn-3", "turn-4"])
    check_conversation(p, c1)
    # Conversation 2 (tool error + retry).
    t2 = [i for i in p.ids if i.startswith("c2-turn-")]
    s2 = [i for i in p.ids if i.startswith("c2-span-")]
    check("conv2_turns_sequential", t2 == ["c2-turn-%d" % n for n in range(1, 8)], t2)
    check("conv2_spans_sequential", s2 == ["c2-span-root", "c2-span-1", "c2-span-2", "c2-span-3", "c2-span-4"], s2)
    check("conv2_turns_match_fixture", t2 == [t["id"] for t in c2.get("turns", [])])
    check("conv2_spans_match_fixture", s2 == [s["id"] for s in c2.get("spans", [])])
    roles2 = ["system", "user", "assistant", "tool", "assistant", "tool", "assistant"]
    check("conv2_turn_roles", [p.roles.get(t) for t in t2] == roles2, p.roles)
    check("conv2_fixture_roles", [t.get("role") for t in c2.get("turns", [])] == roles2)
    check_conversation(p, c2)
    fx2turns = {t["id"]: t for t in c2.get("turns", [])}
    fx2spans = {s["id"]: s for s in c2.get("spans", [])}
    err_span = fx2spans.get("c2-span-2", {})
    retry_span = fx2spans.get("c2-span-3", {})
    check("conv2_tool_error_span", err_span.get("operation") == "execute_tool" and err_span.get("error") is True and err_span.get("status") == "ERROR" and err_span.get("errorType") == "timeout" and err_span.get("attempt") == 1, err_span)
    check("conv2_tool_error_turn", fx2turns.get("c2-turn-4", {}).get("role") == "tool" and fx2turns.get("c2-turn-4", {}).get("error") is True and fx2turns.get("c2-turn-4", {}).get("attempt") == 1, fx2turns.get("c2-turn-4"))
    check("conv2_error_dom", p.attrs.get("c2-turn-4", {}).get("data-error") == "true" and p.attrs.get("c2-span-2", {}).get("data-error") == "true" and "tool_error" in html and "timed out" in html and "ERROR" in html)
    check("conv2_retry_span", retry_span.get("operation") == "execute_tool" and retry_span.get("error") is False and retry_span.get("status") == "OK" and retry_span.get("attempt") == 2 and retry_span.get("retryOf") == "c2-span-2", retry_span)
    check("conv2_retry_turns", fx2turns.get("c2-turn-5", {}).get("attempt") == 2 and fx2turns.get("c2-turn-5", {}).get("spanIds") == ["c2-span-3"] and fx2turns.get("c2-turn-6", {}).get("attempt") == 2 and fx2turns.get("c2-turn-6", {}).get("spanIds") == ["c2-span-3"], (fx2turns.get("c2-turn-5"), fx2turns.get("c2-turn-6")))
    check("conv2_retry_distinct_span", err_span.get("id") != retry_span.get("id") and "Retrying once" in html and "c2-span-3" in html)
    check("conv2_final_after_retry", t2[-1] == "c2-turn-7" and fx2turns.get("c2-turn-7", {}).get("spanIds") == ["c2-span-4"] and fx2spans.get("c2-span-4", {}).get("turnIds") == ["c2-turn-7"])
    check("conv2_attempt_order", [fx2turns.get(t, {}).get("attempt") for t in ["c2-turn-3", "c2-turn-4", "c2-turn-5", "c2-turn-6"]] == [1, 1, 2, 2])
    # Global anchor/link integrity across both conversations.
    idset = set(p.ids)
    dangling = [h for h in p.all_hrefs if h not in idset]
    check("no_dangling_anchors", dangling == [], dangling)
    check("noscript_equivalent_anchors", html.count('href="#turn-') >= 5 and html.count('href="#span-') >= 5 and html.count('href="#c2-turn-') >= 7 and html.count('href="#c2-span-') >= 7)
    print("self_test: %d failure(s)" % len(FAILED))
    return 1 if FAILED else 0

if __name__ == "__main__":
    raise SystemExit(main())
