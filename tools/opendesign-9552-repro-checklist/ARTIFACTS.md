# ARTIFACTS - opendesign-9552-repro-checklist

Publish-bundle record. No edits were made to README.md or data/checklist.csv
here: data/checklist.csv is unchanged (13 rows, step_no 1..13).

## Self-test design

- self_test.py imports and runs the folder's own tool, checklist_rows.py, on the
  real data/checklist.csv: 13 rows, labels exactly FACT or UNKNOWN, 18 FACT
  cells, 8 UNKNOWN cells, 5 rows carrying an UNKNOWN, every row citing the
  source issue, plus render_card(), render_comment(), comment_body.md parity,
  explainer alt/format/cost, main() exit codes and mutated-row rejection
  (wrong source, empty source, empty FACT, valued UNKNOWN, DERIVED label). It
  defines 23 check(s).
- checklist_rows.validate_rows rejects any row whose source is not exactly
  https://github.com/nexu-io/open-design/issues/9552.
- comment_body.md in this folder is render_comment() output byte-for-byte.
- publish_verify.py is an added offline readiness check (13 rows, README
  caveats, prints the files to upload). Untested: self_test.py does not
  exercise it and it was not run by this step.
- Source issue: https://github.com/nexu-io/open-design/issues/9552
- Target dataset: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist
- Files to upload, unchanged: README.md and data/checklist.csv.

## Real self-test output (latest host run, pasted verbatim)

Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46706861285
Ran at: 2026-12-01 17:45 UTC. State: passed. This is the host run of
self_test.py alone in this folder, as recorded in SELFTEST_OUTPUT.md; it is not
a fresh run by the step that wrote this file. The host returns only the last
lines, which are pasted as returned.

~~~
PASS load_rows missing file raises CsvError
PASS load_rows missing column raises CsvError
PASS ARTIFACTS records 23-check design and unchanged data
PASS ARTIFACTS records dataset, issue and host output note
PASS render_comment has FACT/UNKNOWN labels, issue URL and plain UNKNOWN list
PASS comment_body.md matches render_comment() output
PASS comment_body.md has explainer alt text and JPEG-not-PNG note
PASS ARTIFACTS records image cost, format and alt text
self_test: 23 check(s), 0 failed
EXIT=0
~~~

## Publish status

- Dataset URL: NOT YET RETURNED. This step could not run the publish play and
  no URL came back, so none is pasted as live. The intended path is
  https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist
  and it stays unconfirmed until the publish play returns it.
- Nothing was published, posted or uploaded. comment_body.md was not posted to
  nexu-io/open-design #9552.
- Pre-publish bundle verified against the host self-test above: upload
  README.md and data/checklist.csv exactly as they are, with no edits.

## Image record

- File name: explainer.jpeg
- Alt text: Explainer diagram for issue 9552 showing the desktop window disappearing when Claude Code connects over the local OpenDesign MCP server, with background processes and MCP tools still working.
- Format: explainer.jpeg is a JPEG, not a PNG. Image cost: about $0.0032
  (already paid).
- The binary is not an allowed committed file kind, so it is not in the commit;
  the owner places the already-paid image in this folder. Its bytes were not
  verified.

## Plainly unchecked

- No fresh local run of self_test.py by the writing step; the host run after
  this commit (SELFTEST_OUTPUT.md) is the next check.
- README.md, data/checklist.csv and comment_body.md were not re-read or edited
  in this step; their state rests on earlier records.
- publish_verify.py was never run.
- The dataset is not published and its live page was not fetched.
- The issue page was not re-fetched; no Windows reproduction was run.

## Left for the owner

Run the existing Publish a small open dataset play on README.md and
data/checklist.csv, then paste the returned live dataset URL here. Place the
already-paid image as explainer.jpeg. Do not post comment_body.md yet.
