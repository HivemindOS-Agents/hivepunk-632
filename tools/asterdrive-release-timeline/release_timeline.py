#!/usr/bin/env python3
"""Offline AsterDrive release-timeline generator. No network, stdlib only.

Turns release records (tag, date, notes) into timeline rows labelled
FACT (copied from a source), DERIVED (computed from FACT values) or
UNKNOWN (not proven; never invent a date or count). Sample data is
embedded below so the tool and its self-test run alone in this folder.
"""
import json
from datetime import date

SAMPLE_RELEASES = [
    {"tag": "v0.6.0", "date": None, "notes": "Release page listed in research note", "source": "https://github.com/AsterCommunity/AsterDrive/releases/tag/v0.6.0"},
    {"tag": "v0.6.1", "date": None, "notes": "Release page listed in research note", "source": "https://github.com/AsterCommunity/AsterDrive/releases/tag/v0.6.1"},
    {"tag": "v0.7.0", "date": None, "notes": "Release page listed in research note", "source": "https://github.com/AsterCommunity/AsterDrive/releases/tag/v0.7.0"},
    {"tag": "v0.7.3", "date": None, "notes": "Latest release page shown in research note", "source": "https://github.com/AsterCommunity/AsterDrive/releases"},
]

VALID_LABELS = ("FACT", "DERIVED", "UNKNOWN")


def parse_date(value):
    if value is None:
        return None
    return date.fromisoformat(str(value))


def validate_release(rec):
    if not isinstance(rec, dict):
        raise ValueError("release must be an object")
    tag = rec.get("tag", "")
    if not str(tag).startswith("v") or str(tag).count(".") < 1:
        raise ValueError("bad tag: %r" % (tag,))
    if not rec.get("source", "").startswith("https://"):
        raise ValueError("release %s missing https source" % tag)
    if rec.get("date") is not None:
        parse_date(rec["date"])  # raises on bad date
    return True


def load_releases(text):
    """Parse JSON list of releases and validate it. Raises ValueError."""
    try:
        data = json.loads(text)
    except Exception as exc:
        raise ValueError("invalid JSON: %r" % (exc,))
    if not isinstance(data, list) or not data:
        raise ValueError("expected a non-empty list")
    tags = [r.get("tag") for r in data]
    if len(set(tags)) != len(tags):
        raise ValueError("duplicate tags: %r" % (tags,))
    for rec in data:
        validate_release(rec)
    return data


def sample_json():
    return json.dumps(SAMPLE_RELEASES, indent=2)


def build_timeline(releases):
    """Return timeline rows sorted by tag version then date.

Each row: tag, tag_label, date, date_label, days_since_prev, days_label.
Known dates are FACT; computed gaps are DERIVED; missing dates are UNKNOWN
with days_since_prev = None (never 0).
"""
    for rec in releases:
        validate_release(rec)
    def key(rec):
        parts = [int(p) for p in str(rec["tag"]).lstrip("v").split(".")]
        return (parts, rec.get("date") or "")
    ordered = sorted(releases, key=key)
    rows = []
    prev = None
    for rec in ordered:
        d = parse_date(rec.get("date"))
        gap = None
        if prev is not None and d is not None:
            gap = (d - prev).days
        rows.append({
            "tag": rec["tag"], "tag_label": "FACT",
            "date": rec.get("date"), "date_label": "FACT" if d else "UNKNOWN",
            "days_since_prev": gap, "days_label": "DERIVED" if gap is not None else "UNKNOWN",
            "source": rec["source"], "notes": rec.get("notes", ""),
        })
        if d is not None:
            prev = d
    return rows


def render_markdown(rows):
    lines = ["| tag | tag_label | date | date_label | days_since_prev | days_label | source |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            r["tag"], r["tag_label"], r["date"] or "", r["date_label"],
            r["days_since_prev"] if r["days_since_prev"] is not None else "", r["days_label"], r["source"]))
    return "\n".join(lines) + "\n"


def main():
    rows = build_timeline(load_releases(sample_json()))
    print(render_markdown(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
