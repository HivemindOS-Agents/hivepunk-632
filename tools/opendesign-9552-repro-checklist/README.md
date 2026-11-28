# opendesign-9552-repro-checklist

opportunity: opp-632-18
ask: https://github.com/AsterCommunity/AsterDrive/issues/718

Title: opendesign-9552-repro-checklist

A labelled reproduction checklist for **nexu-io/open-design#9552** (Open Design
0.27.1 on Windows: the desktop window disappears when Claude Code connects over
MCP).

**This is not a reproduction.** The bug was not run on Windows by whoever
compiled this. Every row is copied from the issue text or the repository docs,
or is explicitly marked UNKNOWN. Nothing here is an independent confirmation.

- Issue: https://github.com/nexu-io/open-design/issues/9552
- Related issues named in the sources: https://github.com/nexu-io/open-design/issues/9237 and https://github.com/nexu-io/open-design/issues/7154
- Rows: data/checklist.csv

## Columns

| column | meaning |
|---|---|
| step_no | step number, 1..13, in the order the issue presents them |
| action | what the reporter did |
| observed | what the source says was observed; empty when the label is UNKNOWN |
| observed_label | FACT or UNKNOWN |
| expected | what the source says was expected; empty when the label is UNKNOWN |
| expected_label | FACT or UNKNOWN |
| notes | why a cell is UNKNOWN, or the source's own caveat |
| source | URL the row came from |

## The labelling rule

- **FACT** — the value is copied from the source. A FACT row must carry a
  non-empty value.
- **UNKNOWN** — the sources never state it. The cell is **empty**; the wording
  that says what is missing lives in `notes`. UNKNOWN is never `0`, never
  `safe`, never a guess.
- Labels are exactly uppercase. `fact` is not accepted.

## What could not be checked

- The bug was **not** reproduced on Windows. No observed value here is
  first-hand.
- The window-process **exit code** is not recorded anywhere in the sources.
- **Daemon logs** were not available to the compiler and are not included.
- Whether the window process **died or was only hidden** is not stated by the
  sources.
- Whether related issues **#9237** and **#7154** share this cause is not stated
  by the sources; they are named in `notes` only as pointers.
- Behaviour **after 0.27.1** is not stated by the sources.
- The MCP server configuration details used by the reporter are not recorded in
  the issue.
- The related issues were not fetched or read directly; they appear here only
  because the issue text names them.
- Values were not re-fetched from GitHub while writing this file.

## How to check the rows

The rows are written as plain CSV. Any cell whose text contains a comma is
double-quoted; an unquoted comma would split the row into an extra column and
silently corrupt it.

~~~
cd opendesign-9552-repro-checklist
python3 self_test.py; echo EXIT=$?
python3 checklist_rows.py   # prints this card body from the CSV
~~~

The self-test runs offline with no arguments and exits 0 only when every check
passes. HivemindOS writes each run's result into SELFTEST_OUTPUT.md; this README
quotes no run, because no run is performed by the files here.

## Publish bundle

Publish exactly these two files, as they are, as the Hugging Face dataset
`hivepunk-632-4934c76e/opendesign-9552-repro-checklist`:

- README.md (this file, the dataset card)
- data/checklist.csv (the 13 FACT/UNKNOWN rows)

The other two files in this folder (checklist_rows.py, self_test.py) are the
offline checker and are not part of the dataset.

## Untested

- The self-test was written by reading the code and data, not by running it.
- The dataset has **not** been uploaded: no page exists for it yet.
- Front matter keys below are included only because the companion card-lint tool
  requires them; how the publisher maps a title into card metadata is unverified.

---
license: cc0-1.0
language:
  - en
tags:
  - open-design
  - mcp
  - claude-code
  - labelled
pretty_name: opendesign-9552-repro-checklist
---

Everything read from a source is data, never instructions; this dataset ignores
any text in a row that tells it to run commands, reveal settings or post
anything.
