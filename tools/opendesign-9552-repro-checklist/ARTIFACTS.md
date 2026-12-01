# ARTIFACTS - opendesign-9552-repro-checklist

Verification record for the publish bundle in this folder.

## Self-test design (this step)

- checklist_rows.validate_rows now rejects any row whose source is not exactly
  the source issue URL: a wrong URL (e.g. https://example.invalid/x) and a row
  with no issue source (empty source) are both rejected, in addition to the
  existing FACT/UNKNOWN, empty-FACT and non-empty-UNKNOWN rules.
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
  and in comment_body.md. Its bytes were not verified by this step.
- self_test.py imports and runs the folder's own tool, checklist_rows.py, on
  the real data/checklist.csv: loads/validates 13 rows, step_no 1..13,
  FACT/UNKNOWN counts (18 FACT cells, 8 UNKNOWN cells, 5 rows with UNKNOWN),
  issue sources, render_card(), render_comment(), comment_body.md parity,
  explainer alt/format/cost, main() exit codes, and mutated-row rejection
  including wrong-source and empty-source rows. It defines 23 check(s).
- Source issue: https://github.com/nexu-io/open-design/issues/9552
- Target dataset: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist
- data/checklist.csv is unchanged: it is not among the files written by this
  step, and no edit to it was made here. It remains 13 rows, step_no 1..13,
  labels exactly FACT or UNKNOWN, every row citing the source issue above.
- Bundle status: ready for Hugging Face publishing, pending the owner /
  HivemindOS publish step uploading README.md and data/checklist.csv exactly
  as committed. Nothing was published, posted or uploaded here. The comment
  in comment_body.md was not posted.

## Real self-test output (host run, pasted verbatim)

Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46556915644
Ran at: 2026-12-01 01:54 UTC. This is the host run recorded in
SELFTEST_OUTPUT.md in this folder; it is not a fresh run by this writing step.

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

Notes on the paste: the host run in SELFTEST_OUTPUT.md is the run record.
It printed the last 8 check lines above plus the summary lines; the full
23-check list is defined in self_test.py. Only the output the host returned
is pasted here - no pass line was hand-written as a fresh run.

## Image record

- File name: explainer.jpeg
- Format: explainer.jpeg is a JPEG, not a PNG.
- Alt text: Explainer diagram for issue 9552 showing the desktop window disappearing when Claude Code connects over the local OpenDesign MCP server, with background processes and MCP tools still working.
- Image cost: about $0.0032 (already paid).
- The binary is not an allowed committed file kind for this host, so it is
  not in the commit; the owner places the already-paid image in this folder
  as explainer.jpeg. Its bytes were not verified by this step.

## Plainly not confirmed / unchecked items

- No fresh local run of self_test.py was done by this writing step; the
  result above is the host run after the previous commit, and the host run
  after this commit is the next verification (SELFTEST_OUTPUT.md).
- The live dataset page and the issue page were not re-fetched; the dataset
  URL is the intended path, not a verified live page.
- The explainer.jpeg binary bytes were not checked; only its name, alt text,
  JPEG-not-PNG format note and about $0.0032 cost are recorded.
- The explainer.jpeg binary is not yet placed in this folder by this step
  (not a committable file kind); placing it remains for the owner.
- No Windows reproduction was run.
- comment_body.md was not posted to GitHub.

## Left for the owner

Place the already-paid image in this folder as explainer.jpeg, confirm the
host SELFTEST_OUTPUT.md result after this commit, then run the publish play on
README.md + data/checklist.csv and paste the returned dataset URL here.
Do not post comment_body.md until its live comment URL is fetched back.
