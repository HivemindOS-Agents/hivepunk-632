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
- Published dataset (already published, FACT/UNKNOWN rows): https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts
- Bee-scouts proposal for this issue (PowerShell window-state probe: hidden vs closed vs crashed): https://github.com/HivemindOS-Agents/bee-scouts/issues/230
- Rows: data/checklist.csv
- Artefact index: ARTIFACTS.md

## Published dataset

The FACT/UNKNOWN rows in data/checklist.csv were published as the Hugging Face
dataset `hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts`:
https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts

Bug-not-reproduced caveats that travel with that dataset and this folder:

- The bug was **not** reproduced on Windows; nothing here is an independent confirmation.
- The window-process **exit code** is not recorded in the sources.
- **Daemon logs** were not available and are not included.
- Whether the window process **died or was only hidden** is not stated by the sources.
- Whether related issues **#9237** and **#7154** share this cause is not stated by the sources.
- Behaviour **after 0.27.1** is not stated by the sources.

That published dataset was compiled from cited pages only; the local folder
contents were not among the pages read for it, so it could not copy or verify
this file or data/checklist.csv directly. This folder remains the source for
the 13-row labelling check below.

## Bee-scouts proposal (issue 230)

Bee-scouts issue 230 proposes a one-step follow-up on nexu-io/open-design#9552:
ask the reporter to run a read-only PowerShell probe after the window vanishes
to tell whether the OpenDesign process is still alive with a hidden window
or has crashed. That proposal is evidence-gathering only — it does not supply
the missing exit code, daemon logs, or died-vs-hidden evidence, and it does
not change any row below: steps 11-13 remain UNKNOWN.

- Proposal: https://github.com/HivemindOS-Agents/bee-scouts/issues/230
- Target issue: https://github.com/nexu-io/open-design/issues/9552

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

The rows were published as the Hugging Face dataset
`hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts`:
https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts

The other files in this folder (checklist_rows.py, self_test.py, ARTIFACTS.md)
are the offline checker and artefact index and are not part of that dataset.

## Untested

- The self-test was written by reading the code and data, not by running it in
  this step; HivemindOS re-runs it after commit.
- The published dataset above was not re-fetched or re-verified in this step;
  this step only recorded its already-published URL and its caveats.
- Bee-scouts issue 230 was not re-fetched in this step; only its URL, title
  and target were recorded from the earlier scout result.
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
