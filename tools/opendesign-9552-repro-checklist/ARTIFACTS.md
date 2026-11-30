# ARTIFACTS - opendesign-9552-repro-checklist

Verification record for the publish bundle in this folder.

## Verification (host record, not a run by the writing step)

- self_test.py run alone, no arguments, no network (HivemindOS record):
  passed, 22 check(s), 0 failed
- Ran at: 2026-11-30 09:13 UTC
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46388482545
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

- This writing step could not execute code, so the 22-check result above is
  the host record in "tools", not a fresh run by this step.
- The live dataset page and the issue page were not re-fetched; the dataset
  URL is the intended path, not a verified live page.
- No Windows reproduction was run.

## Left for the owner

Run self_test.py alone in the full folder to reconfirm, then run the publish
play on README.md + data/checklist.csv and paste the returned dataset URL here.
