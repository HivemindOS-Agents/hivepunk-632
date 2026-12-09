# opp-632-447 — ZeroErr eRob110I V6 in SimReady Central search?

opportunity: opp-632-447
ask: https://huggingface.co/spaces/nvidia/simready-central/discussions/4
flaw: missing-licence-tag @ 72a9b4f1152220c80b3af7a8867860bebea79567

Ask: https://huggingface.co/spaces/nvidia/simready-central/discussions/4
UNTESTED: made by an AI agent. Correctness UNKNOWN until HivemindOS
logs a passing run in SELFTEST_OUTPUT.md. Run:
python3 tools/opp-632-447/self_test.py

## What it does

Small offline checker: given a SimReady Central search/index dump
(HTML, JSON or text), it reports whether each of the two ZeroErr
eRob110I V6 joint modules merged in PR #41 appears/indexed yet.
Matching is term-based (zeroerr + erob110i + v6, case/hyphen/underscore
insensitive); with repeatable `--module-id ID` it matches exact IDs
instead. No assumed API endpoint is embedded as fact — fetching is
only via an explicit `--url URL` you supply once confirmed.

Because the two default modules share identical terms, one mention
cannot prove both are indexed: by default module A needs each term
once and module B needs a second occurrence of every term, as a
proxy for two distinct index entries. `--min-mentions N` (N >= 1)
raises the base threshold (A: N, B: N+1); it does not affect
exact `--module-id` matching.

Distinct entries: mentions are now counted per entry — a chunk of
the dump (split on closing HTML tags, newlines or quotes) that
contains all terms. Repeating all terms twice inside a single HTML
element or line counts as one mention, not two, so it cannot make
both modules look indexed. Separator-free plain text falls back to
the minimum per-term count. Each result carries `mentions` and
`threshold` (also shown in human output as `mentions X/Y`) so a
near-miss is visible.

## Offline app page (app/index.html)

Open `app/index.html` directly in a browser (no server, no network).
It is a single self-contained page with inline CSS/JS only: paste a
fixture/index dump into the textarea (file-free, nothing uploaded),
set `--min-mentions`, optionally enter exact module IDs (one per
line/comma), toggle `--json`-style output, and press Check. Its
JavaScript mirrors the Python distinct-entry counting, mentions/
threshold fields, exact-ID threshold 1, and separator-free fallback.
The page reports the CLI-equivalent exit meaning (0 all indexed,
1 any missing, 2 invalid --min-mentions) as text; it does not call
the Python file at runtime.

## Run

~~~
python3 simready_zeroerr_check.py --index-file fixtures.json
python3 simready_zeroerr_check.py --index-file INDEX.html --json
python3 simready_zeroerr_check.py --url URL --module-id ID1 --module-id ID2 --json
python3 simready_zeroerr_check.py --index-file INDEX.html --min-mentions 2 --json
cat INDEX.txt | python3 simready_zeroerr_check.py
~~~

Exit 0 = all modules indexed, 1 = at least one missing, 2 = usage,
unreadable file, fetch error, or no input.

## what is untested / not confirmed

UNTESTED until host self-test passes (see top). Could not confirm
from here: exact PR #41 module IDs/names for the two modules, and
SimReady Central's actual public search/index URL or API shape.
Therefore default checking is term-based, exact-ID checking is
opt-in via --module-id, and live mode requires --url. Term/occurrence
presence in a dump is a proxy for indexing; ranking/visibility in
search results was not confirmed. The app page was not browser-tested
from here; self_test.py only checks its contents statically.
