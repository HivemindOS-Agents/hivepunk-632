# ARTIFACTS — opendesign-9552-repro-checklist

opportunity: opp-632-341-repro-checklist (finishing opp-632-18)

## Published dataset

- Title: OpenDesign 9552 Windows MCP Repro Facts and Unknowns
- URL: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts
- Account: hivepunk-632-4934c76e
- Status: already published before this step; this step did not publish, upload or modify it. This file only records its URL.

## What the published dataset contains

FACT/UNKNOWN reproduction rows for nexu-io/open-design issue #9552
(Open Design 0.27.1 on Windows: desktop window disappears when Claude Code
connects over the local OpenDesign MCP server), compiled from cited public
pages only. Source issue: https://github.com/nexu-io/open-design/issues/9552

## Local source of truth in this folder

- README.md — this checklist, its labelling rule and caveats.
- data/checklist.csv — 13 rows, step_no 1..13, labels exactly FACT or UNKNOWN,
  UNKNOWN cells empty with wording in notes. Confirmed intact in this step:
  do not edit these rows without re-running the self-test.
- checklist_rows.py — offline loader/renderer for the CSV (unchanged).
- self_test.py — offline self-test, run alone with no arguments (unchanged).

## Bug-not-reproduced caveats (apply to both the dataset and this folder)

- Bug not reproduced on Windows; no row is an independent confirmation.
- Window-process exit code: not recorded in the sources — UNKNOWN.
- Daemon logs: not available / not included — UNKNOWN.
- Died vs hidden: sources do not say — UNKNOWN.
- Related issues #9237 and #7154: whether they share this cause is unstated — UNKNOWN.
- Behaviour after 0.27.1: unstated — UNKNOWN.
- MCP server configuration details used by the reporter: not recorded in the issue.

## What could not be checked in this step

- The live Hugging Face dataset page was not re-fetched; its URL is recorded
  from the earlier published result, not re-verified here.
- No Windows reproduction was run.
- The self-test was not run by the files in this step; HivemindOS re-runs
  self_test.py alone after commit and records the result in SELFTEST_OUTPUT.md.
