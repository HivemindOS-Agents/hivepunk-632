#!/usr/bin/env python3
"""Self-test for simready_zeroerr_check (no network, no args).
UNTESTED as written: host SELFTEST_OUTPUT.md is sole proof."""
import io
import json
import re
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import simready_zeroerr_check as c  # noqa: E402

FIX = json.loads((BASE / "fixtures.json").read_text(encoding="utf-8"))


def capture(argv, stdin=""):
    old = sys.stdin; sys.stdin = io.StringIO(stdin)
    out, err = io.StringIO(), io.StringIO()
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = c.main(argv)
    finally:
        sys.stdin = old
    return code, out.getvalue(), err.getvalue()


def t_indexed():
    r = c.check_text(FIX["indexed_html"])
    assert r["all_found"] and len(r["modules"]) == 2, r
    code, out, _ = capture(["--json"], stdin=FIX["indexed_html"])
    assert code == 0 and json.loads(out)["all_found"], (code, out)


def t_missing_and_partial():
    for txt in (FIX["empty_index"], FIX["partial_index"]):
        r = c.check_text(txt)
        assert not r["all_found"], r
        code, out, _ = capture([], stdin=txt)
        assert code == 1 and "NOT INDEXED" in out, (code, out)


def t_two_modules_distinguished():
    r = c.check_text(FIX["single_mention"])
    assert [m["found"] for m in r["modules"]] == [True, False], r
    assert not r["all_found"] and r["any_found"], r
    code, out, _ = capture([], stdin=FIX["single_mention"])
    assert code == 1 and "all indexed: False" in out, (code, out)
    r2 = c.check_text(FIX["indexed_html"], min_mentions=2)
    assert [m["found"] for m in r2["modules"]] == [True, False], r2
    code, _, err = capture(["--min-mentions", "0"], stdin=FIX["indexed_html"])
    assert code == 2 and "usage" in err, (code, err)
    code, _, err = capture(["--min-mentions=abc"], stdin=FIX["indexed_html"])
    assert code == 2 and "usage" in err, (code, err)
    code, out, _ = capture(["--min-mentions=1", "--json"], stdin=FIX["indexed_html"])
    assert code == 0 and json.loads(out)["all_found"], (code, out)


def t_distinct_entries_not_repeated_terms():
    repeated_in_one = "<div>ZeroErr eRob110I V6 ZeroErr eRob110I V6</div>"
    r = c.check_text(repeated_in_one)
    assert [m["found"] for m in r["modules"]] == [True, False], r
    assert [m["mentions"] for m in r["modules"]] == [1, 1], r
    assert [m["threshold"] for m in r["modules"]] == [1, 2], r
    two_lines = "ZeroErr eRob110I V6\nzeroerr_erob110i_v6\n"
    r = c.check_text(two_lines)
    assert [m["found"] for m in r["modules"]] == [True, True], r
    assert r["modules"][1]["mentions"] == 2, r
    plain = "zeroerr erob110i v6 zeroerr erob110i v6"
    r = c.check_text(plain)
    assert r["all_found"] and r["modules"][0]["mentions"] == 2, r
    code, out, _ = capture([], stdin=FIX["single_mention"])
    assert "mentions 1/2" in out, (code, out)


def t_exact_ids():
    r = c.check_text("id: zeroerr-erob110i-v6-a", ["zeroerr-erob110i-v6-a", "zeroerr-erob110i-v6-b"])
    assert [m["found"] for m in r["modules"]] == [True, False], r
    assert [m["threshold"] for m in r["modules"]] == [1, 1], r


def t_cli_files_and_errors():
    code, out, _ = capture(["--index-file", str(BASE / "fixtures.json"), "--json"])
    assert code == 0, (code, out)
    code, _, err = capture(["--bogus"])
    assert code == 2 and "usage" in err, (code, err)
    code, _, err = capture(["--index-file", str(BASE / "nope.html")])
    assert code == 2, (code, err)
    code, _, err = capture([])
    assert code == 2, (code, err)
    code, _, err = capture(["--url", "x", "--index-file", "y"])
    assert code == 2, (code, err)


def t_docs():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert "UNTESTED" in text
    for tok in ("simready_zeroerr_check.py", "--index-file", "--url", "--module-id", "--min-mentions", "self_test.py", "discussions/4", "mentions", "app/index.html"):
        assert tok in text, tok


def t_app_page():
    page = BASE / "app" / "index.html"
    assert page.exists(), page
    html = page.read_text(encoding="utf-8")
    low = html.lower()
    # Offline/self-contained: no external scripts, styles, links or network calls.
    assert "<script src" not in low and "<link" not in low
    assert not re.search(r"\bsrc\s*=", low) and not re.search(r"\bhref\s*=", low), html[:500]
    for tok in ("http://", "https://", "fetch(", "xmlhttprequest", "websocket", "import("):
        assert tok not in low, tok
    assert "<textarea" in low and "</textarea>" in low
    # Controls mirroring CLI flags.
    for tok in ("minmentions", "--min-mentions", "moduleids", "--module-id", "jsonstyle", "--json"):
        assert tok in low, tok
    # JS distinct-entry / mentions logic mirroring Python.
    for tok in ("entrymentions", "normalize", "mentions", "threshold", "minmentions+idx", "zeroerr", "erob110i"):
        assert tok in low, tok
    assert re.search(r"split\(/</", html), "entry split on closing tags missing"
    assert "chunks.length<=1" in html or "chunks.length <= 1" in html
    assert "all_found" in html and "any_found" in html


TESTS = [t_indexed, t_missing_and_partial, t_two_modules_distinguished, t_distinct_entries_not_repeated_terms, t_exact_ids, t_cli_files_and_errors, t_docs, t_app_page]


def main():
    failed = 0
    for t in TESTS:
        try:
            t(); print("PASS " + t.__name__.replace("t_", "", 1))
        except Exception as exc:
            failed += 1; print("FAIL %s: %r" % (t.__name__, exc))
    print("self_test: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
