# ARTIFACTS - opendesign-9552-repro-checklist

Verification record for the publish bundle in this folder.

## Self-test design

- checklist_rows.validate_rows rejects any row whose source is not exactly
  the source issue URL: a wrong URL (e.g. https://example.invalid/x) and a row
  with no issue source (empty source) are both rejected, in addition to the
  FACT/UNKNOWN, empty-FACT and non-empty-UNKNOWN rules.
- checklist_rows.render_comment() renders comment_body.md from the unchanged
  data/checklist.csv: a 13-row table with FACT/UNKNOWN labels, the issue URL,
  a plain UNKNOWN list (steps 2, 9, 11, 12, 13), what could not be checked,
  related issues #9237 and #7154, and the explainer image line below.
- comment_body.md in this folder is that render_comment() output, byte-for-byte
  as produced by the function (self_test.py compares the two).
- Explainer image: explainer.jpeg. Alt text: Explainer diagram for issue 9552 showing the desktop window disappearing when Claude Code connects over the local OpenDesign MCP server, with background processes and MCP tools still working.
- Format: explainer.jpeg is a JPEG, not a PNG. Image cost: about $0.0032 (already paid).
- The explainer.jpeg binary is not among the text files this host commits, so
  the binary itself remains for the owner to place in this folder as
  explainer.jpeg; the alt text, format note and cost above are recorded here
  and in comment_body.md. Its bytes were not verified.
- self_test.py imports and runs the folder's own tool, checklist_rows.py, on
  the real data/checklist.csv: loads/validates 13 rows, step_no 1..13,
  FACT/UNKNOWN counts (18 FACT cells, 8 UNKNOWN cells, 5 rows with UNKNOWN),
  issue sources, render_card(), render_comment(), comment_body.md parity,
  explainer alt/format/cost, main() exit codes, and mutated-row rejection
  including wrong-source and empty-source rows. It defines 23 check(s).
- Source issue: https://github.com/nexu-io/open-design/issues/9552
- Target dataset: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist
- data/checklist.csv is unchanged: no edit to it was made in this step or the
  previous one. It remains 13 rows, step_no 1..13, labels exactly FACT or
  UNKNOWN, every row citing the source issue above.

## Real self-test output (latest host run, pasted verbatim)

Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46580189493
Ran at: 2026-12-01 05:03 UTC. This is the host run of self_test.py alone in
this folder, as recorded in SELFTEST_OUTPUT.md; it is not a fresh run by the
step that wrote this file. State reported: passed.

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

Notes on the paste: the host returns only the last lines of the run, so the
eight check lines above plus the summary are all that is pasted. The full
23-check list is defined in self_test.py. No pass line was hand-written.

## Publish status

- Gate: self_test.py passed alone offline on the host run above, so the
  existing dataset publish path may run on README.md and data/checklist.csv
  exactly as committed.
- Dataset URL: NOT YET RETURNED. This step could not run the publish play and
  no dataset URL has come back, so none is pasted here as live. The intended
  path is https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist
  and it is unconfirmed until the publish play returns it.
- Nothing was published, posted or uploaded by this step. The comment in
  comment_body.md was not posted to nexu-io/open-design #9552.

## Image record

- File name: explainer.jpeg
- Format: explainer.jpeg is a JPEG, not a PNG.
- Alt text: Explainer diagram for issue 9552 showing the desktop window disappearing when Claude Code connects over the local OpenDesign MCP server, with background processes and MCP tools still working.
- Image cost: about $0.0032 (already paid).
- The binary is not an allowed committed file kind for this host, so it is
  not in the commit; the owner places the already-paid image in this folder
  as explainer.jpeg. Its bytes were not verified.

## Plainly not confirmed / unchecked items

- No fresh local run of self_test.py was done by the writing step; the result
  above is the host run, and the host run after this commit is the next check
  (SELFTEST_OUTPUT.md).
- README.md and data/checklist.csv were not re-read in this step; their
  unchanged state rests on earlier records.
- The dataset is not published and its live page was not fetched; the dataset
  URL is the intended path only.
- The issue page was not re-fetched.
- The explainer.jpeg binary bytes were not checked and the file is not yet in
  this folder.
- No Windows reproduction was run.
- comment_body.md was not posted to GitHub.

## Left for the owner

Run the existing Publish a small open dataset play on README.md and
data/checklist.csv, then paste the returned dataset URL here. Place the
already-paid image as explainer.jpeg. Do not post comment_body.md until its
live comment URL can be fetched back.
