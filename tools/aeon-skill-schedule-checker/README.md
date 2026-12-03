# Aeon skill & schedule checker (opp-632-364)

opportunity: opp-632-364

## GOAL

Offline checker over a pinned aeonfun/aeon snapshot of its skills and
`aeon.yml` schedules, that allows the documented reactive schedule: a
reactive schedule names events and is not required to carry a cron
expression. It lives in its own folder under `tools/`.

Pinned upstream:
https://github.com/aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823
(commit `43516abfa6ed578c3ff40f740b7279f3a0bd7823`)

## What it does

`aeon_skill_schedule_checker.py` (stdlib only, no network): parses the
documented `schedules:` subset of `aeon.yml`, validates cron/interval/
reactive schedules (reactive allowed without cron), duplicate names and
unknown skills, validates SKILL.md frontmatter, and can scan a real
checkout directory (`skills/**/SKILL.md` plus root `aeon.yml`).
Pinned fixtures are embedded so the self-test runs alone.

`snapshot_report.py` emits labelled FACT/DERIVED/UNKNOWN report rows
(JSON or CSV). `dataset_export.py` builds export rows under the name
`aeon-skill-schedule-pinned-fixtures` with columns `dataset,
pinned_commit, kind, name, label, label_definition, detail, source`.
`dataset_validate.py` validates such rows/JSONL/CSV. `publish_preflight.py`
re-validates generated rows and checks DATASET_CARD.md and
FORUM_POST_DRAFT.md carry the pinned commit, labels, limits, passing
self-test statement, dataset link and draft wording.
`test_publish_preflight.py` is its separate standalone test.

`check_card_freshness.py` (stdlib only, runs alone, no network) checks
only that DATASET_CARD.md and FORUM_POST_DRAFT.md are not stale: each
must contain pinned commit `43516abfa6ed578c3ff40f740b7279f3a0bd7823`,
must cite the latest self-test run `46985854808` with `20 check(s)` and
`0 failed`, and must cite no older run id. It exits 1 and prints
`STALE ...` problems otherwise, 0 and a `fresh:` line when both pass.
In Python: `check_card_freshness.check_files(card_text, forum_text)`
returns problems. **UNTESTED**: not run locally or by the host; the
host self-test only runs `self_test.py`.

`test_check_card_freshness.py` (stdlib only, runs alone, no network)
is the standalone test for `check_card_freshness.py`:

~~~
python3 test_check_card_freshness.py   # untested until run
~~~

It imports `check_card_freshness` and exercises 7 checks, printing
`PASS`/`FAIL` per check and exiting 0 only if all pass:

- fresh pass: a synthetic card/forum pair carrying the pinned commit
  plus `run 46985854808` with `20 check(s), 0 failed` returns no problems;
- real files pass: the actual DATASET_CARD.md and FORUM_POST_DRAFT.md
  (currently citing run 46985854808) return no problems;
- stale-run rejection: replacing `46985854808` with older `46974274124`
  in either file is flagged;
- missing pinned commit: removing `43516abfa6ed578c3ff40f740b7279f3a0bd7823`
  is flagged;
- missing latest run and wrong check count (`19 check(s)` vs `20`)
  are flagged;
- newer-run flagging: citing `47033251986` (numerically newer than
  `46985854808`) is flagged as "newer than ...; update checker",
  so a newer host run must be adopted by updating the checker
  constants, not by weakening the check.

**UNTESTED**: `test_check_card_freshness.py` has not been run locally
or by the host; the host self-test only runs `self_test.py` and does
not run this file. No result is claimed for it.

`self_test.py` is the 20-check version (checker, snapshot dirs, report,
`dataset_export.py`, `dataset_validate.py`); host runs 46982981060,
46985854808 and 47035308974 (2026-12-03 04:27 UTC), each
20 check(s), 0 failed, EXIT=0. It does not cover `publish_preflight.py`,
`test_publish_preflight.py`, `check_card_freshness.py` or
`test_check_card_freshness.py`. No local run is claimed here.

## Reconciliation with card/forum citations

DATASET_CARD.md and FORUM_POST_DRAFT.md cite host run `46985854808`
(20 check(s), 0 failed, 2026-12-02 22:31 UTC) at pinned commit
`43516abfa6ed578c3ff40f740b7279f3a0bd7823`; that is exactly the
`LATEST_RUN` in `check_card_freshness.py`, so the checker should pass
on them (untested). Host run `47035308974` (2026-12-03 04:27 UTC,
20 check(s), 0 failed) is newer but not yet cited in either document.
Updating the citations to `47035308974` without also updating the
checker constants would make the checker flag them as newer than
`46985854808` and exit 1; update both together in a follow-up step.

## How to run

~~~
python3 aeon_skill_schedule_checker.py   # pinned fixtures
python3 aeon_skill_schedule_checker.py /path/to/aeon/checkout
python3 snapshot_report.py
python3 dataset_export.py
python3 dataset_validate.py aeon-skill-schedule-pinned-fixtures.jsonl
python3 publish_preflight.py
python3 test_publish_preflight.py        # untested until run
python3 check_card_freshness.py          # untested until run
python3 test_check_card_freshness.py     # untested until run
python3 self_test.py                     # offline self-test
~~~

## Real pinned checkout attempt

Blocker (earlier step): no network/git capability, so aeonfun/aeon at
the pinned commit could not be checked out and no real-snapshot CLI
run exists. No real-checkout output is claimed. Owner: after checkout
run the checker/report/export commands above and paste real output
into ARTIFACTS.md; fix only implementation issues (never self_test.py
or fixtures).

## Untested

- `check_card_freshness.py`, `test_check_card_freshness.py`,
  `test_publish_preflight.py` and `publish_preflight.py` have never
  been run locally or on the host. On current files
  `check_card_freshness.py` is expected to pass (card/forum cite
  run 46985854808, 20 check(s), 0 failed), subject to that untested
  status; if a host run newer than 46985854808 is adopted (latest
  known: 47035308974), update the checker constants rather than
  weakening the check.
- Fixtures are synthetic samples in the documented shape; the live
  pinned snapshot was not fetched, so fixture keys may differ from
  real `aeon.yml`. Real pinned checkout remains untested.
- YAML parser covers only the documented subset; dataset rows for a
  real checkout are untested. Nothing was posted, published or
  uploaded.
