# ARTIFACTS - opendesign-9552-repro-checklist

Verification record for the publish bundle in this folder.

## Self-test design (this step)

- checklist_rows.validate_rows now rejects any row whose source is not exactly
  the source issue URL: a wrong URL (e.g. https://example.invalid/x) and a row
  with no issue source (empty source) are both rejected, in addition to the
  existing FACT/UNKNOWN, empty-FACT and non-empty-UNKNOWN rules.
- self_test.py imports and runs the folder's own tool, checklist_rows.py, on
  the real data/checklist.csv: loads/validates 13 rows, step_no 1..13,
  FACT/UNKNOWN counts (18 FACT cells, 8 UNKNOWN cells, 5 rows with UNKNOWN),
  issue sources, render_card(), main() exit codes, and mutated-row rejection
  including wrong-source and empty-source rows. It defines 19 check(s).
- Passing output: run self_test.py alone with no arguments and no network;
  this writing step did not execute it, so no pass line is hand-written here.
  Passing output is logged by the HivemindOS host run into SELFTEST_OUTPUT.md
  in this folder; that host file is the run record. The host run after this
  commit is the verification, and a failing run will show there.
- Source issue: https://github.com/nexu-io/open-design/issues/9552
- Target dataset: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist
- data/checklist.csv is unchanged: it is not among the files written by this
  step, and no edit to it was made here. It remains 13 rows, step_no 1..13,
  labels exactly FACT or UNKNOWN, every row citing the source issue above.
- Bundle status: ready for Hugging Face publishing, pending the owner /
  HivemindOS publish step uploading README.md and data/checklist.csv exactly
  as committed. Nothing was published, posted or uploaded here.

## Plainly not confirmed

- This writing step did not execute code, so the 19-check result is the host
  run after commit (SELFTEST_OUTPUT.md), not a fresh run by this step.
- The live dataset page and the issue page were not re-fetched; the dataset
  URL is the intended path, not a verified live page.
- No Windows reproduction was run.

## Left for the owner

Confirm the host SELFTEST_OUTPUT.md result, then run the publish play on
README.md + data/checklist.csv and paste the returned dataset URL here.
