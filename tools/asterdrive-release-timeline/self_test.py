#!/usr/bin/env python3
"""Self-test for asterdrive-release-timeline. Run alone: python3 self_test.py
Offline, no arguments. Imports release_timeline and checks it on sample
and synthetic data. Exit 0 only when every check passes."""
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import release_timeline as rt  # noqa: E402

PASSED, FAILED = [], []


def check(name, fn):
    try:
        fn(); PASSED.append(name)
    except Exception as exc:
        FAILED.append("%s (%r)" % (name, exc))


def expect(cond, msg):
    if not cond:
        raise AssertionError(msg)


def main():
    def files_exist():
        for n in ("release_timeline.py", "README.md", "ARTIFACTS.md", "self_test.py"):
            expect((BASE / n).is_file(), "missing %s" % n)

    def sample_parses():
        data = rt.load_releases(rt.sample_json())
        expect([r["tag"] for r in data] == ["v0.6.0", "v0.6.1", "v0.7.0", "v0.7.3"], data)

    def sample_timeline_sorted_and_unknown_dates():
        rows = rt.build_timeline(rt.load_releases(rt.sample_json()))
        expect([r["tag"] for r in rows] == ["v0.6.0", "v0.6.1", "v0.7.0", "v0.7.3"], rows)
        expect(all(r["date_label"] == "UNKNOWN" and r["days_since_prev"] is None for r in rows), rows)

    def dated_gap_is_derived():
        recs = [{"tag": "v1.0.0", "date": "2026-01-01", "notes": "", "source": "https://example.test/a"},
                {"tag": "v1.1.0", "date": "2026-01-11", "notes": "", "source": "https://example.test/b"}]
        rows = rt.build_timeline(recs)
        expect(rows[1]["days_since_prev"] == 10 and rows[1]["days_label"] == "DERIVED", rows)
        expect(rows[0]["date_label"] == "FACT", rows)

    def duplicate_tags_rejected():
        bad = json.dumps([rt.SAMPLE_RELEASES[0], rt.SAMPLE_RELEASES[0]])
        try:
            rt.load_releases(bad)
        except ValueError:
            return
        raise AssertionError("duplicate tags accepted")

    def bad_tag_and_missing_source_rejected():
        for rec in ([{"tag": "1.0", "source": "https://example.test"}], [{"tag": "v1.0", "source": ""}]):
            try:
                rt.validate_release(rec)
            except ValueError:
                continue
            raise AssertionError("accepted %r" % (rec,))

    def invalid_json_rejected():
        try:
            rt.load_releases("not json")
        except ValueError:
            return
        raise AssertionError("invalid JSON accepted")

    def render_has_labels_and_sources():
        out = rt.render_markdown(rt.build_timeline(rt.load_releases(rt.sample_json())))
        for token in ("v0.7.3", "UNKNOWN", "https://github.com/AsterCommunity/AsterDrive/releases"):
            expect(token in out, "render missing %s" % token)

    def readme_and_artifacts():
        readme = (BASE / "README.md").read_text(encoding="utf-8")
        for t in ("FACT", "DERIVED", "UNKNOWN", "Untested", "python3 self_test.py"):
            expect(t in readme, "README missing %s" % t)
        art = (BASE / "ARTIFACTS.md").read_text(encoding="utf-8")
        for t in ("SELFTEST_OUTPUT.md", "Untested", "unchecked"):
            expect(t in art, "ARTIFACTS missing %s" % t)

    tests = [
        ("all expected files exist", files_exist),
        ("sample data parses with expected tags", sample_parses),
        ("sample timeline sorted, missing dates are UNKNOWN not 0", sample_timeline_sorted_and_unknown_dates),
        ("dated gap is DERIVED", dated_gap_is_derived),
        ("duplicate tags rejected", duplicate_tags_rejected),
        ("bad tag and missing source rejected", bad_tag_and_missing_source_rejected),
        ("invalid JSON rejected", invalid_json_rejected),
        ("render has labels and sources", render_has_labels_and_sources),
        ("README and ARTIFACTS record labels and untested status", readme_and_artifacts),
    ]
    for name, fn in tests:
        check(name, fn)
    for n in PASSED:
        print("PASS " + n)
    for n in FAILED:
        print("FAIL " + n)
    print("self_test: %d check(s), %d failed" % (len(PASSED) + len(FAILED), len(FAILED)))
    print("EXIT=%d" % (0 if not FAILED else 1))
    return 0 if not FAILED else 1


if __name__ == "__main__":
    sys.exit(main())
