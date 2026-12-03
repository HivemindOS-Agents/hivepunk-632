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

`test_run_standalone_checks.py` (stdlib only, runs alone, no
network) is the standalone test for `run_standalone_checks.py`:

~~~
python3 test_run_standalone_checks.py   # untested until run
~~~

It imports `run_standalone_checks` and verifies, without running
the full aggregation (it never calls `main()` with no arguments),
printing `PASS`/`FAIL` per check and exiting 0 only if all pass:

- `SCRIPTS` is a list of `.py` names with no duplicates;
- every listed script exists in this folder (a listed script
  missing from the folder fails);
- the expected list exactly matches the standalone scripts
  present in the folder (`test_*.py` including this test, plus
  `check_card_freshness.py` and `publish_preflight.py`), so a
  new standalone script not added to the list fails;
- `test_run_standalone_checks.py` itself is now included in
  `SCRIPTS` (explicitly checked);
- `self_test.py` and `check_real_checkout.py` are excluded;
- `run_one()` on a missing script returns exit code 2 with a
  `MISSING` line;
- `main()` on an unknown script name returns exit code 2.

**UNTESTED**: it has not been run locally or by the host; the
host self-test only runs `self_test.py`. No result is claimed.

`run_standalone_checks.py` (stdlib only, runs alone, no network)
aggregates the standalone checkers/tests:

~~~
python3 run_standalone_checks.py   # untested until run
python3 run_standalone_checks.py test_check_real_checkout.py  # subset
~~~

With no arguments it runs each no-argument standalone checker/test
in this folder via subprocess (`sys.executable`, this folder as the
working directory, 60s timeout per script): `check_card_freshness.py`,
`publish_preflight.py`, `test_check_card_freshness.py`,
`test_check_real_checkout.py`, `test_publish_preflight.py`,
`test_publish_preflight_fixtures.py` and (this step)
`test_run_standalone_checks.py`. It deliberately excludes
`self_test.py` (the host self-test), `check_real_checkout.py` (it
needs a checkout-path argument; it is covered through
`test_check_real_checkout.py`), and the main checker/report/export
scripts. Optional arguments name a subset of the listed scripts.
For each script it prints `PASS`/`FAIL` with the exit code and the
last output lines, then a summary; it exits 0 only if every script
exits 0, 1 if any script fails, and 2 on usage errors or a missing
script. **UNTESTED**: it has not been run locally or by the host;
the host self-test only runs `self_test.py`. No aggregate result is
claimed for it.

`test_publish_preflight_fixtures.py` (stdlib only, runs alone, no
network) is a separate fixture-only standalone test for
`publish_preflight.py`:

~~~
python3 test_publish_preflight_fixtures.py   # untested until run
~~~

It builds synthetic card/forum text in memory at pinned commit
`43516abfa6ed578c3ff40f740b7279f3a0bd7823` and exercises 5 checks,
printing `PASS`/`FAIL` per check and exiting 0 only if all pass:

- good pair: card/forum carrying the pinned commit, synthetic-fixture
  limits, FACT/DERIVED/UNKNOWN, untested real checkout, run
  `47035308974` with `20 check(s), 0 failed`, dataset link and
  draft-not-posted wording passes;
- missing card: an empty card fails;
- stale run: replacing `47035308974` with older `46974274124` fails;
- missing pinned commit: removing
  `43516abfa6ed578c3ff40f740b7279f3a0bd7823` fails;
- draft-not-posted: removing draft/not-posted wording from the
  forum text fails.

It adapts to `publish_preflight.py`'s two-argument card/forum check
function by name/signature inspection and normalises list/bool
returns. **UNTESTED**: it has not been run locally or by the host;
the host self-test only runs `self_test.py`. No result is claimed.

`check_card_freshness.py` (stdlib only, runs alone, no network) checks
only that DATASET_CARD.md and FORUM_POST_DRAFT.md are not stale: each
must contain pinned commit `43516abfa6ed578c3ff40f740b7279f3a0bd7823`,
must cite the latest self-test run `47035308974` with `20 check(s)` and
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
  plus `run 47035308974` with `20 check(s), 0 failed` returns no problems;
- real files pass: the actual DATASET_CARD.md and FORUM_POST_DRAFT.md
  (currently citing run 47035308974) return no problems;
- stale-run rejection: replacing `47035308974` with older `46974274124`
  in either file is flagged;
- missing pinned commit: removing `43516abfa6ed578c3ff40f740b7279f3a0bd7823`
  is flagged;
- missing latest run and wrong check count (`19 check(s)` vs `20`)
  are flagged;
- newer-run flagging: citing `47040000000` (numerically newer than
  `47035308974`) is flagged as "newer than ...; update checker",
  so a newer host run must be adopted by updating the checker
  constants, not by weakening the check.

**UNTESTED**: `test_check_card_freshness.py` has not been run locally
or by the host; the host self-test only runs `self_test.py` and does
not run this file. No result is claimed for it.

`check_real_checkout.py` (stdlib only, runs alone, no network)
verifies a local aeonfun/aeon checkout before it is trusted:

~~~
python3 check_real_checkout.py /path/to/aeon/checkout   # untested until run
~~~

It fails clearly (exit 1; exit 2 on usage, printing `FAIL ...`)
if the checkout path is missing/not a directory, if `skills/` or
`aeon.yml` is missing, or if its git HEAD is not the pinned commit
`43516abfa6ed578c3ff40f740b7279f3a0bd7823`. HEAD is read with
`git -C <path> rev-parse HEAD` when git is available; when git is
unavailable or cannot read the repo it falls back to resolving
`.git/HEAD` (and `packed-refs`) directly, and fails clearly if
HEAD still cannot be verified. On success it exits 0 and prints
an `ok:` line. In Python: `check_real_checkout.check_checkout(path)`
returns problems. It checks only identity (commit, `skills/`,
`aeon.yml`); skill/schedule contents remain the job of
`aeon_skill_schedule_checker.py` on the same checkout.

**UNTESTED**: `check_real_checkout.py` has not been run locally or
by the host (the host self-test only runs `self_test.py`), and no
real pinned checkout of aeonfun/aeon was available in the step
that wrote it, so no real-checkout result is claimed for it.

`test_check_real_checkout.py` (stdlib only, runs alone, no network)
is the standalone test for `check_real_checkout.py`:

~~~
python3 test_check_real_checkout.py   # untested until run
~~~

It imports `check_real_checkout` and exercises 7 checks against
temp-dir fixtures, printing `PASS`/`FAIL` per check and exiting 0
only if all pass:

- missing path: a non-existent checkout path fails;
- empty checkout: a directory with no `.git`, no `skills/` and no
  `aeon.yml` fails on all three;
- pinned commit pass: a fake checkout whose `.git/HEAD` is the
  pinned commit `43516abfa6ed578c3ff40f740b7279f3a0bd7823` with
  `skills/` and `aeon.yml` returns no problems;
- wrong commit: a HEAD differing from the pinned commit fails;
- missing `skills/` fails, and missing `aeon.yml` fails;
- missing or empty `.git/HEAD` fails.

**UNTESTED**: `test_check_real_checkout.py` has not been run locally
or by the host; the host self-test only runs `self_test.py` and does
not run this file. No result is claimed for it.

`self_test.py` is the 20-check version (checker, snapshot dirs, report,
`dataset_export.py`, `dataset_validate.py`); host runs 46982981060,
46985854808, 47035308974 and 47041242851 (2026-12-03 05:15 UTC), each
20 check(s), 0 failed, EXIT=0. It does not cover `publish_preflight.py`,
`test_publish_preflight.py`, `test_publish_preflight_fixtures.py`,
`check_card_freshness.py`,
`test_check_card_freshness.py`, `check_real_checkout.py`,
`test_check_real_checkout.py`, `run_standalone_checks.py` or
`test_run_standalone_checks.py`. No local
run is claimed here.

## Reconciliation with card/forum citations

DATASET_CARD.md and FORUM_POST_DRAFT.md cite host run `47035308974`
(20 check(s), 0 failed, 2026-12-03 04:27 UTC) at pinned commit
`43516abfa6ed578c3ff40f740b7279f3a0bd7823`; that is exactly the
`LATEST_RUN` in `check_card_freshness.py`, so the checker should pass
on them (untested). If a newer host run supersedes `47035308974`,
update the citations and the checker constants together, or the
checker will flag them as newer than `47035308974` and exit 1.

## How to run

~~~
python3 aeon_skill_schedule_checker.py   # pinned fixtures
python3 aeon_skill_schedule_checker.py /path/to/aeon/checkout
python3 snapshot_report.py
python3 dataset_export.py
python3 dataset_validate.py aeon-skill-schedule-pinned-fixtures.jsonl
python3 publish_preflight.py
python3 test_publish_preflight.py        # untested until run
python3 test_publish_preflight_fixtures.py  # untested until run
python3 check_card_freshness.py          # untested until run
python3 test_check_card_freshness.py     # untested until run
python3 check_real_checkout.py /path/to/aeon/checkout  # untested until run
python3 test_check_real_checkout.py      # untested until run
python3 run_standalone_checks.py         # untested until run
python3 test_run_standalone_checks.py    # untested until run
python3 self_test.py                     # offline self-test
~~~

## Real pinned checkout attempt

Blocker (earlier step): no network/git capability, so aeonfun/aeon at
the pinned commit could not be checked out and no real-snapshot CLI
run exists. No real-checkout output is claimed. Owner: after checkout
run the checker/report/export commands above and paste real output
into ARTIFACTS.md; fix only implementation issues (never self_test.py
or fixtures). `check_real_checkout.py` should be run first on the
checkout and its real output pasted into ARTIFACTS.md as well.

## Untested

- `check_card_freshness.py`, `test_check_card_freshness.py`,
  `test_publish_preflight.py`, `test_publish_preflight_fixtures.py`,
  `publish_preflight.py`, `run_standalone_checks.py`,
  `test_run_standalone_checks.py`,
  `check_real_checkout.py` and the new `test_check_real_checkout.py`
  have never been run locally or on the host.
  On current files `check_card_freshness.py` is expected to pass
  (card/forum cite run 47035308974, 20 check(s), 0 failed), subject
  to that untested status; if a host run newer than 47035308974 is
  adopted, update the checker constants rather than weakening the check.
- Fixtures are synthetic samples in the documented shape; the live
  pinned snapshot was not fetched, so fixture keys may differ from
  real `aeon.yml`. Real pinned checkout remains untested.
- YAML parser covers only the documented subset; dataset rows for a
  real checkout are untested. Nothing was posted, published or
  uploaded.
