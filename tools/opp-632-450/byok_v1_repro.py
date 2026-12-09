#!/usr/bin/env python3
"""Repro for opp-632-450: BYOK OpenAI-compatible runs drop /v1.

Models the two paths described in the issue side by side, stdlib only,
no network:

- Settings connection test: uses the entered base URL as-is
  (``<base>/models``), so ``https://api.example.com/v1`` works.
- Buggy BYOK runtime normalization: strips a trailing ``/v1``
  (as if an SDK would re-add it) and then appends
  ``/chat/completions`` directly, so the version segment is lost:
  ``https://api.example.com/chat/completions``.
- Fixed normalization: never strip path segments; strip only a
  trailing slash, and append ``/v1`` only when the base has no
  version segment, so runtime and Settings agree.

Usage: python3 byok_v1_repro.py [--json]
Exit 0 = bug reproduced on at least one case and fix agrees on all;
1 = bug not reproduced / fix disagrees; 2 = usage error.
UNTESTED until the host self-test runs; see README.md.
"""
import json
import sys

CASES = [
    "https://api.example.com/v1",
    "https://api.example.com/v1/",
    "https://proxy.example.com/prefix/v1",
    "https://api.example.com",
    "https://api.example.com/v2",
]


def _strip_trailing_slash(url):
    return url.rstrip("/")


def settings_test_url(base):
    """Connection-test path: base as entered + /models (adds /v1 if absent)."""
    b = _strip_trailing_slash(base)
    if b.rsplit("/", 1)[-1] in ("v1", "v2"):
        return b + "/models"
    return b + "/v1/models"


def buggy_runtime_url(base):
    """Buggy runtime path: strip trailing /v1, then append endpoint."""
    b = _strip_trailing_slash(base)
    if b.endswith("/v1"):
        b = b[: -len("/v1")]
    return b + "/chat/completions"


def fixed_base(base):
    """Fixed normalization: keep every path segment; add /v1 only if absent."""
    b = _strip_trailing_slash(base)
    if b.rsplit("/", 1)[-1] not in ("v1", "v2"):
        b = b + "/v1"
    return b


def fixed_runtime_url(base):
    return fixed_base(base) + "/chat/completions"


def expected_chat_url(base):
    """What the runtime should hit: same versioned prefix as Settings."""
    return settings_test_url(base)[: -len("/models")] + "/chat/completions"


def run_cases(cases=CASES):
    rows = []
    for base in cases:
        sett = settings_test_url(base)
        buggy = buggy_runtime_url(base)
        fixed = fixed_runtime_url(base)
        expected = expected_chat_url(base)
        rows.append({
            "base": base,
            "settings_test_url": sett,
            "runtime_buggy_url": buggy,
            "runtime_fixed_url": fixed,
            "expected_chat_url": expected,
            "bug_dropped_version": buggy != expected,
            "fix_agrees": fixed == expected,
        })
    return rows


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    rest = [a for a in args if a != "--json"]
    if rest:
        print("usage: byok_v1_repro.py [--json]", file=sys.stderr)
        return 2
    rows = run_cases()
    reproduced = any(r["bug_dropped_version"] for r in rows)
    fixed_ok = all(r["fix_agrees"] for r in rows)
    if json_mode:
        print(json.dumps({"cases": rows, "bug_reproduced": reproduced,
                          "fix_agrees_all": fixed_ok}, indent=2))
    else:
        for r in rows:
            print("base:            %s" % r["base"])
            print("  settings test: %s" % r["settings_test_url"])
            print("  runtime buggy: %s  %s" % (r["runtime_buggy_url"],
                  "<-- /v1 DROPPED" if r["bug_dropped_version"] else ""))
            print("  runtime fixed: %s  %s" % (r["runtime_fixed_url"],
                  "OK" if r["fix_agrees"] else "MISMATCH"))
        print("bug reproduced: %s; fix agrees on all cases: %s" % (reproduced, fixed_ok))
    return 0 if (reproduced and fixed_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
