#!/usr/bin/env python3
"""Self-test for simready_zeroerr_check (no network, no args).
UNTESTED as written: host SELFTEST_OUTPUT.md is sole proof."""
import io
import json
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
    # Raising the base threshold makes even a double mention insufficient
    # for module B (needs 3 occurrences when --min-mentions 2).
    r2 = c.check_text(FIX["indexed_html"], min_mentions=2)
    assert [m["found"] for m in r2["modules"]] == [True, False], r2
    code, _, err = capture(["--min-mentions", "0"], stdin=FIX["indexed_html"])
    assert code == 2 and "usage" in err, (code, err)
    code, _, err = capture(["--min-mentions=abc"], stdin=FIX["indexed_html"])
    assert code == 2 and "usage" in err, (code, err)
    code, out, _ = capture(["--min-mentions=1", "--json"], stdin=FIX["indexed_html"])
    assert code == 0 and json.loads(out)["all_found"], (code, out)


def t_exact_ids():
    r = c.check_text("id: zeroerr-erob110i-v6-a", ["zeroerr-erob110i-v6-a", "zeroerr-erob110i-v6-b"])
    assert [m["found"] for m in r["modules"]] == [True, False], r


def t_cli_files_and_errors():
    code, out, _ = capture(["--index-file", str(BASE / "fixtures.json"), "--json"])
    assert code == 0, (code, out)  # fixture mentions all terms at least twice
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
    for tok in ("simready_zeroerr_check.py", "--index-file", "--url", "--module-id", "--min-mentions", "self_test.py", "discussions/4"):
        assert tok in text, tok


TESTS = [t_indexed, t_missing_and_partial, t_two_modules_distinguished, t_exact_ids, t_cli_files_and_errors, t_docs]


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
