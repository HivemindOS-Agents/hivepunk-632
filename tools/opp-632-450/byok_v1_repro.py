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

Bases already ending in ``/chat/completions`` or ``/models`` have
that endpoint suffix stripped first in *all three* paths, so e.g.
``.../v1/chat/completions`` is treated as base ``.../v1`` rather than
becoming ``.../v1/chat/completions/v1/chat/completions``.

Usage:
  python3 byok_v1_repro.py [--json] [--base URL ...]
Exit 0 = bug reproduced on at least one case and fix agrees on all;
1 = bug not reproduced / fix disagrees; 2 = usage error.
UNTESTED until the host self-test runs; see README.md.
"""
import json
import re
import sys

CASES = [
    "https://api.example.com/v1",
    "https://api.example.com/v1/",
    "https://proxy.example.com/prefix/v1",
    "https://api.example.com",
    "https://api.example.com/v2",
    "https://api.example.com/v1/chat/completions",
    "https://api.example.com/chat/completions",
]

_VERSION_RE = re.compile(r"^v\d+(?:beta\d*)?$", re.IGNORECASE)
_ENDPOINT_SUFFIXES = ("/chat/completions", "/models")


def _strip_trailing_slash(url):
    return url.rstrip("/")


def _strip_endpoint(url):
    """Strip one trailing endpoint suffix (/chat/completions or /models)."""
    b = _strip_trailing_slash(url)
    for suffix in _ENDPOINT_SUFFIXES:
        if b.endswith(suffix):
            return b[: -len(suffix)]
    return b


def _has_version_segment(url):
    """True when the last path segment looks like v1, v2, v3, v1beta..."""
    last = _strip_trailing_slash(url).rsplit("/", 1)[-1]
    return bool(_VERSION_RE.match(last))


def settings_test_url(base):
    """Connection-test path: base as entered + /models (adds /v1 if absent)."""
    b = _strip_endpoint(base)
    if _has_version_segment(b):
        return b + "/models"
    return b + "/v1/models"


def buggy_runtime_url(base):
    """Buggy runtime path: strip trailing version segment, then append endpoint."""
    b = _strip_endpoint(base)
    if _has_version_segment(b):
        b = b.rsplit("/", 1)[0]
    return b + "/chat/completions"


def fixed_base(base):
    """Fixed normalization: keep every path segment; add /v1 only if absent."""
    b = _strip_endpoint(base)
    if not _has_version_segment(b):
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


def _parse_args(args):
    """Return (json_mode, cases) or raise ValueError for usage errors."""
    json_mode = False
    cases = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            json_mode = True; i += 1
        elif a == "--base":
            if i + 1 >= len(args) or not args[i + 1].strip():
                raise ValueError("--base requires a URL")
            cases.append(args[i + 1].strip()); i += 2
        elif a.startswith("--base="):
            val = a.split("=", 1)[1].strip()
            if not val:
                raise ValueError("--base requires a URL")
            cases.append(val); i += 1
        else:
            raise ValueError("unknown argument: %s" % a)
    return json_mode, (cases or list(CASES))


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        json_mode, cases = _parse_args(args)
    except ValueError as exc:
        print("usage: byok_v1_repro.py [--json] [--base URL ...]", file=sys.stderr)
        print("error: %s" % exc, file=sys.stderr)
        return 2
    rows = run_cases(cases)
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
