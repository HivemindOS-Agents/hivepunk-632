# opp-632-462 — embedded wallet rating criteria (structured draft)

opportunity: opp-632-462
ask: https://github.com/walletbeat/walletbeat/issues/1871
SKILL.md: see SKILL.md in this folder for the validator/scorer contract.
app: offline browser page at app/index.html (see below).

UNTESTED: this commit is UNTESTED pending the host run; check SELFTEST_OUTPUT.md in this folder after the host runs self_test.py. No run output is claimed here. The previous commit's host run failed with a JSONDecodeError (line 28, char 5463) in wallet_rating_criteria.json; that delimiter error is fixed in this commit by rewriting the JSON whole — correctness is UNKNOWN until the host re-runs the self-test on this commit.

## What this is
A machine-readable draft of embedded-wallet rating criteria as check definitions, plus a tiny offline validator/scorer. Each criterion in wallet_rating_criteria.json has: id, title, category, weight (all 12 sum to 100), severity, a check (boolean or enum), evidence_required, and pass_if. Categories: custody, security, portability, transparency, privacy.

## Provenance — plainly unconfirmed
Proposed source: JAW-suggested criteria via https://github.com/walletbeat/walletbeat/issues/1871

That issue text could NOT be retrieved or verified from the environment that wrote this folder. The JSON therefore carries status: provisional_unverified and says so in provenance.verification. Treat every criterion as a draft to reconcile line-by-line against issue 1871 — ids, wording, weights and thresholds may differ from JAW's actual ask. Do not cite this file as JAW's or WalletBeat's wording until reconciled.

## Usage
~~~
python3 check_criteria.py wallet_rating_criteria.json
python3 check_criteria.py wallet_rating_criteria.json --json
python3 check_criteria.py wallet_rating_criteria.json PROFILE.json
python3 self_test.py
~~~
Profile shape (one entry per criterion id):
~~~
{"custody-model": {"status": "pass", "evidence": ["custody statement URL"]}}
~~~
Statuses: pass (needs non-empty evidence, else pass_without_evidence and incomplete), fail, not_applicable (excluded from denominator). Missing/unknown status = not_assessed. Unknown ids are an error. Exit 0 = valid and (if scored) complete, 1 = invalid/incomplete, 2 = usage/IO error. --json emits {ok, errors, criteria, provenance_status, score?}. Full contract: SKILL.md.

## Offline app page (app/)
Open app/index.html directly (no server/network/external scripts): paste criteria JSON and optionally a profile JSON, click Validate / score. It mirrors check_criteria.py in-browser: schema_version 1, unique ids, required title/category/weight/severity/check/evidence_required/pass_if, enum values >=2 unique, weights sum to 100, then weighted scoring with the same pass/fail/not_applicable/evidence rules; shows an exit-style 0/1 line or the --json shape if the JSON box is ticked. No file picker and no exit code 2 in the browser; malformed JSON is reported as an error line. Prefilled with a small 2-criterion sample (weights 60+40), not the shipped 12-criterion file. Browser behaviour is UNTESTED from here — owner should open it and try the sample, then paste the shipped wallet_rating_criteria.json.

## Limits / untested
- UNTESTED pending host self-test on this commit (previous host run failed on the JSON delimiter error now fixed; see top). Browser app UNTESTED from here.
- Criteria content is provisional and unverified against the source issue (see above); scoring is a weighted-sum draft, not an endorsed rating methodology.
- Evidence strings are only checked non-empty; this tool does not fetch URLs or judge evidence quality.
- check_criteria.py and self_test.py are unchanged in this commit (the JSON fix, SKILL.md, app/index.html and this README are the changes).
- Left for owner: check SELFTEST_OUTPUT.md, open app/index.html, diff criteria against WalletBeat issue 1871, adjust ids/weights if JAW supplied specific thresholds, then decide any rating use.
