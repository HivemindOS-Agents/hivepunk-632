# Aeon skill & schedule checker (opp-632-364)

opportunity: opp-632-364

## GOAL

Offline checker over a pinned aeonfun/aeon snapshot of its skills and
`aeon.yml` schedules, that allows the documented reactive schedule: a
reactive schedule names events and is not required to carry a cron
expression. It lives in its own folder under `tools/` and edits no
other tool.

Pinned upstream:
https://github.com/aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823
(commit `43516abfa6ed578c3ff40f740b7279f3a0bd7823`)

## What it does

`aeon_skill_schedule_checker.py` (stdlib only, no network):

- `parse_aeon_yml(text)` - parses the documented `schedules:` subset of
  `aeon.yml` (name/skill/type, cron, interval `every_minutes`, and
  reactive `events` inline `[a, b]` or block list).
- `check_schedules(schedules, skills)` - validates schedule types
  (`cron` / `interval` / `reactive`), 5-field cron expressions with
  per-field ranges, positive interval minutes, reactive schedules with
  at least one event, duplicate names, and unknown skill references.
  The reactive schedule is allowed without cron.
- `check_skills(skills)` / `parse_skill_md(text)` - validates skill
  registrations (unique name, non-empty description) and parses
  SKILL.md `---` frontmatter (`name:` / `description:`).
- `check_all(yml_text, skills)` - full check; returns a list of
  problems, empty means OK.
- `scan_snapshot(root)` / `check_snapshot_dir(root)` - read-only scan
  of a real checkout directory: reads `aeon.yml` at the root and every
  `skills/**/SKILL.md` (sorted), reuses the validation above
  (reactive allowed without cron), and returns problems prefixed by
  relative file path.
- Pinned fixtures (`GOOD_YML`, `GOOD_SKILLS`, `GOOD_SKILL_MD`) are
  embedded in the module, labelled with the pinned commit, so the
  self-test runs alone in this folder.

`snapshot_report.py` reuses the checker to emit labelled report
rows (JSON or CSV) for a checkout directory or the pinned fixtures:
FACT for each parsed skill/schedule entry, DERIVED for counts computed
from them, UNKNOWN for a reactive schedule's absent cron (empty,
never guessed).

`dataset_export.py` builds a dataset-ready export directly
from `snapshot_report.py` output under the new name
`aeon-skill-schedule-pinned-fixtures`. Columns:
`dataset, pinned_commit, kind, name, label, label_definition,
detail, source`. Labels: FACT = copied from the parsed source;
DERIVED = count computed from FACT entries; UNKNOWN = not proven
(e.g. reactive schedule's absent cron, detail empty, never guessed).
Sources: the pinned fixtures, or a checkout's `aeon.yml` and
`skills/**/SKILL.md` when a directory argument is given. No dataset
is published, posted or uploaded by this step; this is only the
in-repo export a future publish step could use.

`dataset_validate.py` validates such an export before any publish
step uses it: exact fields, dataset name, pinned commit, labels and
label definitions, empty UNKNOWN detail, DERIVED counts, and
duplicates, for rows, JSONL or CSV. In Python:
`dataset_validate.validate_rows(rows)` /
`validate_jsonl(text)` / `validate_csv(text)`.

`publish_preflight.py` is the last gate before a publish step: it
re-validates the `dataset_export.py`-generated rows and checks
`DATASET_CARD.md` and `FORUM_POST_DRAFT.md` carry the pinned
commit, synthetic-fixture limits, FACT/DERIVED/UNKNOWN labels,
untested-real-checkout wording, a passing self-test statement,
the dataset link and draft-not-posted wording. In Python:
`publish_preflight.check_preflight(rows, card_text, forum_text)`
returns problems, empty means ready.

`self_test.py` covers `dataset_export.py` for the pinned
fixtures (dataset rows carry dataset name, `pinned_commit`,
`label` and `label_definition`, and the JSONL/CSV renderings
round-trip), `dataset_validate.py` (valid rows/JSONL/CSV
accepted, tampered pinned commit, label definition or UNKNOWN
detail rejected) and `publish_preflight.py` (good card/forum
accepted, missing synthetic-limit wording rejected). That is
21 check(s) in total (previously 20, which passed as run
46982981060 on 2026-12-02 22:15 UTC); the host run after this
commit is the proof, and no local run is claimed here.

## How to run

~~~
python3 aeon_skill_schedule_checker.py   # checks the pinned fixtures
python3 aeon_skill_schedule_checker.py /path/to/aeon/checkout  # scan a real checkout
python3 snapshot_report.py               # labelled report on pinned fixtures (JSON)
python3 snapshot_report.py /path/to/aeon/checkout  # labelled report on a real checkout
python3 dataset_export.py                # dataset-ready JSONL on pinned fixtures
python3 dataset_export.py /path/to/aeon/checkout  # dataset-ready JSONL on a real checkout
python3 dataset_validate.py aeon-skill-schedule-pinned-fixtures.jsonl  # validate an export
python3 publish_preflight.py             # check card + forum draft + generated rows are publish-ready
python3 self_test.py                     # offline self-test, no args, no network
~~~

In Python: `dataset_export.build_dataset()` /
`dataset_export.render_csv(rows)` / `dataset_export.render_jsonl(rows)`.
Save an export with e.g. `python3 dataset_export.py > aeon-skill-schedule-pinned-fixtures.jsonl`,
then `python3 dataset_validate.py aeon-skill-schedule-pinned-fixtures.jsonl`
and `python3 publish_preflight.py`.

## Real pinned checkout attempt

Attempted earlier: check out aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823 and run the checker CLI
against it, recording its real output in ARTIFACTS.md.

Exact blocker: this step has no network/git capability available,
so the checkout could not be performed from here and no CLI run
against a real snapshot exists. No real-checkout output is claimed
in ARTIFACTS.md, and the dataset export is built only from the
pinned fixtures until that run happens.

Owner run (one command after checkout):

~~~
python3 aeon_skill_schedule_checker.py /path/to/aeon/checkout
python3 snapshot_report.py /path/to/aeon/checkout
python3 dataset_export.py /path/to/aeon/checkout
~~~

Paste its real output into ARTIFACTS.md; fix only implementation
issues it reveals (never self_test.py or fixtures).

## Untested

- The embedded fixtures are synthetic samples in the documented shape;
  the live pinned snapshot was not fetched in the step that wrote this
  tool, so fixture keys may differ from the real `aeon.yml` at that
  commit. Compare against a real checkout at the pinned commit before
  relying on it.
- Snapshot-directory validation, snapshot_report, dataset_export,
  dataset_validate and publish_preflight were exercised only on
  temp-dir synthetic checkouts built by self_test.py and on the
  pinned fixtures; a real pinned checkout remains untested (see
  blocker above), so real-world layouts (different skills path,
  extra aeon.yml keys) are untested.
- dataset_export.py rows for a real checkout remain untested; the
  self-test coverage (21 check(s) total) exercises only the
  pinned fixtures. No output is fabricated here.
- The YAML parser covers only the documented subset above; other
  `aeon.yml` keys (anchors, nested maps) are reported as problems,
  not silently accepted.
- `python3 self_test.py` was not run by the writing step; the host run
  writes its result to SELFTEST_OUTPUT.md in this folder (see
  ARTIFACTS.md).
- Nothing was posted, published or uploaded.
