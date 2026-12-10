# opp-632-462 — embedded wallet rating criteria (structured draft)

opportunity: opp-632-462
ask: https://github.com/walletbeat/walletbeat/issues/1871

UNTESTED: this commit is UNTESTED pending the host run; check SELFTEST_OUTPUT.md in this folder after the host runs self_test.py. No run output is claimed here.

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
Statuses: pass (needs non-empty evidence, else pass_without_evidence and incomplete), fail, not_applicable (excluded from denominator). Missing/unknown status = not_assessed. Unknown ids are an error. Exit 0 = valid and (if scored) complete, 1 = invalid/incomplete, 2 = usage/IO error. --json emits {ok, errors, criteria, provenance_status, score?}.

## Limits / untested
- UNTESTED pending host self-test on this commit; browser use: none (no app page).
- Criteria content is provisional and unverified against the source issue (see above); scoring is a weighted-sum draft, not an endorsed rating methodology.
- Evidence strings are only checked non-empty; this tool does not fetch URLs or judge evidence quality.
- Left for owner: check SELFTEST_OUTPUT.md, diff criteria against WalletBeat issue 1871, adjust ids/weights, then decide any rating use.
