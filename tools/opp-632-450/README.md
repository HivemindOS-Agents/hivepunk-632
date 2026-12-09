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
In this repro the buggy path is modeled as stripping any trailing
version segment (`v1`, `v2`, `v3`, `v1beta`-style), so custom
`--base` URLs with other versions also reproduce the drop.

## Run the repro

~~~
python3 byok_v1_repro.py          # human-readable side-by-side table
python3 byok_v1_repro.py --json   # same rows as JSON
python3 byok_v1_repro.py --base https://api.example.com/v3 --json
python3 byok_v1_repro.py --base https://api.example.com/v1/chat/completions --json
~~~

Stdlib only, no network: URLs are constructed strings, never fetched.
Default cases: `/v1`, `/v1/`, a `/prefix/v1` proxy base, a bare host
with no version, `/v2`, and bases already ending in
`/chat/completions` (with and without `/v1`). `--base URL`
(repeatable, or `--base=URL`) replaces the default cases with your
own. Exit 0 = bug reproduced on >=1 case and the fixed normalization
agrees with the expected (Settings) prefix on all; 1 = not reproduced
/ fix disagrees; 2 = usage error (unknown flag, or --base with
no/empty value).
Version-segment detection covers `v1`, `v2`, `v3`, `v1beta`-style last
segments.

Endpoint-suffixed bases: a trailing `/chat/completions` or `/models`
is stripped once in all three modeled paths before version handling,
so `.../v1/chat/completions` is treated as base `.../v1` (fixed:
`.../v1/chat/completions`, Settings: `.../v1/models`) instead of
gaining a second version segment or endpoint.

## The fix

draft_fix.patch shows the smallest correction: in the base-URL
normalizer, stop stripping `/v1`; strip only a trailing slash and
append `/v1` only when the entered base has no version segment.
`fixed_base()` in byok_v1_repro.py is the runnable Python equivalent;
adapt names to the real codebase. It also strips a trailing
`/chat/completions` or `/models` endpoint suffix first.

## Untested / not confirmed

UNTESTED until the host self-test passes (see top). The two paths are
modeled from the issue description; the actual function names/lines
in the upstream repo could not be confirmed from here — check them
against issue 9847 before sending the patch upstream. Multiple
version-like segments (`/v1` appearing mid-path) are handled by only
inspecting the last segment.
