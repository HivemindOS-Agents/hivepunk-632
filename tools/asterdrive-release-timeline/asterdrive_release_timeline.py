#!/usr/bin/env python3
"""Offline release timeline builder (stdlib only).

Reads a pinned local JSON fixture, validates releases
(FACT tag/date/source), rejects duplicate tags, computes
DERIVED day gaps sorted by date, and renders a timeline.
Usage: python3 asterdrive_release_timeline.py [--json] <fixture.json>
Exit 0 ok, 1 validation/JSON error, 2 no argument.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

TAG_RE = re.compile(r"^v\d+\.\d+\.\d+$")
PINNED_COMMIT = "local-pinned-fixture"


def load_fixture(path):
    text = Path(path).read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("invalid JSON: %s" % exc) from exc
    if not isinstance(data, dict) or not isinstance(data.get("releases"), list):
        raise ValueError("fixture must be an object with a releases array")
    return data["releases"]


def validate(releases):
    if not releases:
        raise ValueError("no releases in fixture")
    seen = set()
    parsed = []
    for i, r in enumerate(releases):
        if not isinstance(r, dict):
            raise ValueError("release %d: not an object" % i)
        tag = r.get("tag")
        if not isinstance(tag, str) or not TAG_RE.match(tag):
            raise ValueError("release %d: bad tag %r" % (i, tag))
        if tag in seen:
            raise ValueError("duplicate tag %s" % tag)
        seen.add(tag)
        d = r.get("date")
        if not isinstance(d, str):
            raise ValueError("release %s: bad date %r" % (tag, d))
        try:
            y, m, day = (int(x) for x in d.split("-"))
            when = date(y, m, day)
        except (ValueError, TypeError):
            raise ValueError("release %s: bad date %r" % (tag, d)) from None
        if d != when.isoformat():
            raise ValueError("release %s: bad date %r" % (tag, d))
        source = r.get("source")
        if not isinstance(source, str) or not source.strip():
            raise ValueError("release %s: missing source" % tag)
        parsed.append({"tag": tag, "date": d, "source": source.strip(), "_when": when})
    parsed.sort(key=lambda r: (r["_when"], r["tag"]))
    return parsed


def build(releases):
    parsed = validate(releases)
    gaps = []
    for a, b in zip(parsed, parsed[1:]):
        gaps.append({"from": a["tag"], "to": b["tag"], "days": (b["_when"] - a["_when"]).days})
    clean = [{"tag": r["tag"], "date": r["date"], "source": r["source"]} for r in parsed]
    return {"releases": clean, "gaps": gaps}


def render(summary):
    lines = ["Release timeline (FACT releases, DERIVED gaps, UNKNOWN: anything not in fixture)"]
    gap_by_to = {g["to"]: g["days"] for g in summary["gaps"]}
    for r in summary["releases"]:
        line = "FACT %s %s source=%s" % (r["date"], r["tag"], r["source"])
        if r["tag"] in gap_by_to:
            line += " DERIVED gap=%d day(s)" % gap_by_to[r["tag"]]
        lines.append(line)
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args:
        print("usage: asterdrive_release_timeline.py [--json] <fixture.json>", file=sys.stderr)
        return 2
    try:
        summary = build(load_fixture(args[0]))
    except (ValueError, OSError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    if json_mode:
        print(json.dumps(summary, sort_keys=True, indent=2))
    else:
        print(render(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
