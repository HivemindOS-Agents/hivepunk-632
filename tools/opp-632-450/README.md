# opp-632-450 — BYOK base URL drops /v1 (repro + draft fix)

opportunity: opp-632-450
ask: https://github.com/nexu-io/open-design/issues/9847

UNTESTED: made by an AI agent. This code was not run locally by its
author; correctness is UNKNOWN until HivemindOS logs a passing run
in SELFTEST_OUTPUT.md (written only by that host run). Run:
python3 tools/opp-632-450/self_test.py

## The bug (issue https://github.com/nexu-io/open-design/issues/9847)

The Settings connection test uses the entered BYOK base URL as-is, so
`https://api.example.com/v1` + `/models` succeeds. The runtime
normalization path strips a trailing `/v1` (as if an SDK would
re-add it) and then appends `/chat/completions` directly, hitting
`https://api.example.com/chat/completions` — the version segment is
gone, so the same credentials pass Settings and fail at runtime.

## Run the repro

~~~
python3 byok_v1_repro.py          # human-readable side-by-side table
python3 byok_v1_repro.py --json   # same rows as JSON
~~~

Stdlib only, no network: URLs are constructed strings, never fetched.
Cases: `/v1`, `/v1/`, a `/prefix/v1` proxy base, a bare host with no
version, and `/v2`. Exit 0 = bug reproduced on >=1 case and the fixed
normalization agrees with the expected (Settings) prefix on all;
1 = not reproduced / fix disagrees; 2 = usage error.

## The fix

draft_fix.patch shows the smallest correction: in the base-URL
normalizer, stop stripping `/v1`; strip only a trailing slash and
append `/v1` only when the entered base has no version segment
(`v1`/`v2`). `fixed_base()` in byok_v1_repro.py is the runnable
Python equivalent; adapt names to the real codebase.

## Untested / not confirmed

UNTESTED until the host self-test passes (see top). The two paths are
modeled from the issue description; the actual function names/lines
in the upstream repo could not be confirmed from here — check them
against issue 9847 before sending the patch upstream. Multiple
version-like segments (`/v1` appearing mid-path) are handled by only
inspecting the last segment.
