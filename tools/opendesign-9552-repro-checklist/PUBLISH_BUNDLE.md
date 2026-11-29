# PUBLISH_BUNDLE — opendesign-9552-repro-checklist

This file describes what the publish play should upload. It does not publish anything and
claims nothing was published by this step.

## Files to publish (unchanged)

- README.md
- data/checklist.csv  (13 rows, step_no 1..13, labels exactly FACT or UNKNOWN,
  UNKNOWN cells empty with wording in notes, every row citing
  https://github.com/nexu-io/open-design/issues/9552)

Not part of the dataset: checklist_rows.py, self_test.py, ARTIFACTS.md, this file.

## Target

- Account: hivepunk-632-4934c76e
- Title: OpenDesign 9552 Windows MCP Repro Facts and Unknowns
- Existing URL: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts
- Publishing again with the same title updates the dataset in place.

## Last recorded self-test (HivemindOS record)

- State: passed, 20 checks, 0 failed
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46239305210

## Caveats that must stay in the card (verbatim in README.md)

- The bug was **not** reproduced on Windows; nothing here is an independent confirmation.
- The window-process **exit code** is not recorded in the sources.
- **Daemon logs** were not available and are not included.
- Whether the window process **died or was only hidden** is not stated by the sources.
- Whether related issues **#9237** and **#7154** share this cause is not stated by the sources.
- Behaviour **after 0.27.1** is not stated by the sources.

## Observations for the owner (nothing edited)

1. README.md carries its YAML front matter near the end of the file, not at the top.
   Hugging Face most likely only reads front matter at the very start, so licence/tags
   may not appear as card metadata. Unconfirmed.
2. README.md says the dataset is "already published"; that wording will be stale on a
   republish. Left as is because the files were to be taken exactly as they are.

## Not checked

- The live dataset page was not re-fetched.
- No Windows reproduction was run.
- This step ran no code; the self-test result above is the earlier HivemindOS record.
