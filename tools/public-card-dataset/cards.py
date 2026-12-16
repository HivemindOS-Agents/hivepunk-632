#!/usr/bin/env python3
"""Build a small dataset from locally saved public HivemindOS agent cards.

Stdlib-only, offline. Input files are data only: they are expected to be
public cards already saved locally by the operator. Only whitelisted public
fields are kept; email addresses and phone-like numbers are redacted, and
any other field (including any field whose name suggests contact details)
is dropped. Every output row cites its source_url and records what could
not be checked.
"""
import csv
import io
import json
import re
import sys
from pathlib import Path

__all__ = ["redact", "extract_record", "load_cards", "records_from_text",
           "to_jsonl", "to_csv", "process_file", "main", "FIELDS"]

FIELDS = ["agent_id", "display_name", "title", "description", "source_url", "tools", "could_not_check"]

_EMAIL_RX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RX = re.compile(r"(?<!\d)(?:\+?\d[\d .()-]{7,}\d)(?!\d)")
_URL_RX = re.compile(r"https?://[^\s\"'<>]+")
_BLOCKED_PARTS = ("email", "mail", "phone", "mobile", "telegram", "whatsapp", "address", "password", "token", "secret", "key")


def redact(text):
    s = "" if text is None else str(text)
    s = _EMAIL_RX.sub("[redacted-email]", s)
    s = _PHONE_RX.sub(lambda m: "[redacted-phone]" if sum(c.isdigit() for c in m.group(0)) >= 8 else m.group(0), s)
    return s.strip()


def _pick(card, names):
    if not isinstance(card, dict):
        return ""
    lowered = {}
    for k, v in card.items():
        lk = str(k).strip().lower()
        lowered[lk] = v
        if any(p in lk for p in _BLOCKED_PARTS):
            continue
    for n in names:
        if n in lowered:
            v = lowered[n]
            if isinstance(v, (list, tuple)):
                return ";".join(redact(x) for x in v if str(x).strip())
            if isinstance(v, dict):
                continue
            return redact(v)
    return ""


def extract_record(card, fallback_source=""):
    if not isinstance(card, dict):
        return None
    source = _pick(card, ("source_url", "url", "profile_url", "card_url", "link", "href"))
    if not source:
        m = _URL_RX.search(redact(_pick(card, ("description", "bio", "title", "name"))))
        source = m.group(0).rstrip(".,)") if m else ""
    notes = []
    if not source:
        source = redact(fallback_source) if fallback_source else ""
        notes.append("could not check: no public source_url on card and none supplied")
    else:
        notes.append("source_url taken from card/fallback; live page not re-checked in this offline run")
    agent_id = _pick(card, ("agent_id", "agentid", "id", "token_id", "tokenid"))
    if not agent_id:
        notes.append("could not check: agent_id missing on card")
    title = _pick(card, ("title", "headline"))
    description = _pick(card, ("description", "bio", "summary", "about"))[:400]
    if not description:
        notes.append("could not check: description missing on card")
    tools = _pick(card, ("tools", "tool", "skills", "capabilities"))
    name = _pick(card, ("display_name", "name", "agent_name", "handle", "username")).split("@")[0]
    notes.append("only whitelisted public fields kept; emails/phones redacted; non-public fields dropped without checking them")
    return {
        "agent_id": agent_id,
        "display_name": name,
        "title": title,
        "description": description,
        "source_url": source,
        "tools": tools,
        "could_not_check": "; ".join(notes),
    }


def records_from_text(text, fallback_source=""):
    s = "" if text is None else str(text).strip()
    if not s:
        return []
    cards = []
    try:
        data = json.loads(s)
        if isinstance(data, dict) and isinstance(data.get("cards"), list):
            cards = data["cards"]
        elif isinstance(data, list):
            cards = data
        elif isinstance(data, dict):
            cards = [data]
    except Exception:
        for line in s.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                m = _URL_RX.search(line)
                cards.append({"description": line, "source_url": m.group(0) if m else fallback_source})
                continue
            if isinstance(obj, dict):
                cards.append(obj)
    out = []
    for c in cards:
        r = extract_record(c, fallback_source=fallback_source)
        if r is not None:
            out.append(r)
    return out


def load_cards(path, fallback_source=""):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return records_from_text(text, fallback_source=fallback_source)


def to_jsonl(records):
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=False) + "\n" for r in records)


def to_csv(records):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, extrasaction="ignore")
    w.writeheader()
    for r in records:
        w.writerow({k: r.get(k, "") for k in FIELDS})
    return buf.getvalue()


def process_file(path, fallback_source=""):
    return load_cards(path, fallback_source=fallback_source)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, out_path, source, targets = "jsonl", "", "", []
    i = 0
    def need(val):
        print("missing value for option", file=sys.stderr); return None
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: cards.py [--format jsonl|csv] [--out FILE] [--source-url URL] INPUT [INPUT...]")
            return 0
        elif a == "--format" or a == "--out" or a == "--source-url":
            i += 1
            if i >= len(argv):
                need(a); return 2
            if a == "--format": fmt = argv[i]
            elif a == "--out": out_path = argv[i]
            else: source = argv[i]
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a.startswith("--out="): out_path = a.split("=", 1)[1]
        elif a.startswith("--source-url="): source = a.split("=", 1)[1]
        elif a.startswith("-"):
            print("unknown option: %s" % a, file=sys.stderr); return 2
        else:
            targets.append(a)
        i += 1
    if fmt not in ("jsonl", "csv"):
        print("bad --format: %s" % fmt, file=sys.stderr); return 2
    if not targets:
        print("usage: cards.py [--format jsonl|csv] [--out FILE] [--source-url URL] INPUT [INPUT...]", file=sys.stderr)
        return 2
    records = []
    for t in targets:
        p = Path(t)
        if not p.is_file():
            print("unreadable input: %s" % t, file=sys.stderr); return 2
        records.extend(process_file(p, fallback_source=source))
    text = to_csv(records) if fmt == "csv" else to_jsonl(records)
    if out_path:
        Path(out_path).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
