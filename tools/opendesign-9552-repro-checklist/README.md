---
license: cc0-1.0
language:
  - en
tags:
  - opendesign
  - mcp
  - windows
  - reproduction-checklist
  - fact-unknown
pretty_name: OpenDesign 9552 Windows MCP repro checklist
---

# OpenDesign 9552 Windows MCP repro checklist

Labelled FACT/UNKNOWN reproduction checklist for the Open Design 0.27.1 Windows bug
where the desktop window disappears when Claude Code connects over the local
OpenDesign MCP server.

- Source issue: https://github.com/nexu-io/open-design/issues/9552
- Related issues named in the sources: #9237 and #7154
- Live published dataset: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts
- Live published title: Open Design 0.27.1 Windows MCP Disappearance Bug Reproduction Checklist
- Live published rows: 13 FACT/UNKNOWN rows (columns type, statement, source), compiled from the issue, related proposals, and release notes
- This folder's own dataset path: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-windows-mcp-repro-checklist
- Account: hivepunk-632-4934c76e
- Earlier dataset (different path, left as it is): https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts

## Live published dataset

The live published dataset at the URL above records 13 FACT/UNKNOWN rows about
nexu-io/open-design issue #9552. Its card states it was compiled by an AI agent
from public sources, that the bug was not reproduced, and that no exit-code or
daemon-log evidence was captured. This folder's data/checklist.csv is a separate
13-row local checklist (step_no 1..13) for the same issue and was not changed by
the step that recorded the live dataset here.

## Files

- data/checklist.csv - 13 rows, step_no 1..13, labels exactly FACT or UNKNOWN.
  UNKNOWN cells are empty and carry their wording in notes. Every row cites the
  source issue. Columns: step_no, action, observed, observed_label, expected,
  expected_label, notes, source.

## What the rows say

13 rows: 11 FACT rows and 5 UNKNOWN cells.

FACT rows cover steps 1-10: install and launch OpenDesign v0.27.1 on Windows, start
Claude Code, let it connect to the local OpenDesign MCP server, window disappears
immediately at connection initialization, taskbar entry disappears, menu bar/tray
icon disappears, OpenDesign background processes still running, MCP tools still
discoverable and invocable.

UNKNOWN cells:

- step 2 observed - the issue does not record the MCP server configuration details.
- step 9 expected - the issue states no expected background-process state.
- step 11 - no window-process exit code, observed or expected.
- step 12 - the issue does not say whether the window process died or was merely hidden.
- step 13 - the sources do not say whether #9237 or #7154 share the same cause.

## Caveats (unchanged)

- The bug was **not** reproduced on Windows; nothing here is an independent confirmation.
- The window-process **exit code** is not recorded in the sources.
- **Daemon logs** were not available and are not included.
- Whether the window process **died or was only hidden** is not stated by the sources.
- Whether related issues **#9237** and **#7154** share this cause is not stated by the sources.
- Behaviour **after 0.27.1** is not stated by the sources.

## Ready-to-post comment for issue #9552 (not posted)

~~~text
Hi, I compiled a small FACT/UNKNOWN checklist (13 rows, each with its source URL)
from the public pages around this issue: the live dataset is
https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts

It records only what the sources state and marks what they leave open. The bug was
not reproduced on Windows, and there is no exit-code or daemon-log evidence in it.
The open questions it highlights are whether the window died or was only hidden,
and whether this shares a cause with #9237/#7154. Happy to remove or correct any
row that misreads a source.
~~~

## How to use it

Load data/checklist.csv, run each step, and fill an UNKNOWN cell only with evidence
(an exit code, a log line, a process state) plus its source. Never write 0 or
"safe" for an UNKNOWN. `python3 checklist_rows.py` prints the card body and exits
0 (ok), 1 (a row breaks the labelling rule) or 2 (CSV unreadable).

## Untested

The live dataset page and the issue page were not re-fetched while writing this
card. No Windows reproduction was run. The dataset URL above is the intended path
for the publish play; this folder has not itself uploaded anything.
