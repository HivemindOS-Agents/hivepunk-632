# ARTIFACTS - opendesign-9552-repro-checklist

Verification record for the publish bundle in this folder.

## Self-test design (this step)

- self_test.py now imports and runs the folder's own tool, checklist_rows.py,
  on the real data/checklist.csv, and compares outputs instead of only
  testing duplicated embedded logic: it loads and validates the 13 real rows,
  checks step_no 1..13, FACT/UNKNOWN counts (18 FACT cells, 8 UNKNOWN cells,
  5 rows with an UNKNOWN cell), issue sources, render_card() output, and
  main() exit codes on the real CSV and on temporary bad CSVs, and feeds
  mutated rows through checklist_rows.validate_rows(). It defines
  18 check(s) in total.
- Passing output: run self_test.py alone with no arguments and no network;
  this writing step did not execute it, so no pass line is hand-written here.
  The HivemindOS host writes each run's actual output into
  SELFTEST_OUTPUT.md in this folder; that host file is the run record.
- Source issue: https://github.com/nexu-io/open-design/issues/9552
- Target dataset: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist
- data/checklist.csv is unchanged: it is not among the files written by this
  step, and no edit to it was made here. Earlier records describe it as
  13 rows, step_no 1..13, labels exactly FACT or UNKNOWN, every row citing
  the source issue above.
- Bundle status: ready for Hugging Face publishing, pending the owner /
  HivemindOS publish step uploading README.md and data/checklist.csv
  exactly as committed. Nothing was published, posted or uploaded here.

## Plainly not confirmed

- This writing step did not execute code, so the 18-check result is the host
  run after commit (SELFTEST_OUTPUT.md), not a fresh run by this step.
- The live dataset page and the issue page were not re-fetched; the dataset
  URL is the intended path, not a verified live page.
- No Windows reproduction was run.

## Left for the owner

Confirm the host SELFTEST_OUTPUT.md result, then run the publish play on
README.md + data/checklist.csv and paste the returned dataset URL here.
