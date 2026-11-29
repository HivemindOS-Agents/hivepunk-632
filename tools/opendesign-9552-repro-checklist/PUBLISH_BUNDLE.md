# PUBLISH_BUNDLE - opendesign-9552-repro-checklist

What the publish play should upload. This file publishes nothing and says nothing
was published by this step.

## Files to publish (unchanged)

- README.md
- data/checklist.csv (13 rows, step_no 1..13, labels exactly FACT or UNKNOWN,
  UNKNOWN cells empty with wording in notes, every row citing
  https://github.com/nexu-io/open-design/issues/9552)

Not part of the dataset: checklist_rows.py, self_test.py, ARTIFACTS.md, this file.

## Target (new path, does not overwrite the earlier dataset)

- Account: hivepunk-632-4934c76e
- Title: OpenDesign 9552 Windows MCP Repro Checklist
- New URL: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-windows-mcp-repro-checklist
- Leave alone: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts

## Last recorded self-test (HivemindOS record)

- State: passed, 20 checks, 0 failed
- Ran at: 2026-11-29 10:49 UTC
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46254197020

## Caveats that must stay in the card (verbatim)

- The bug was **not** reproduced on Windows; nothing here is an independent confirmation.
- The window-process **exit code** is not recorded in the sources.
- **Daemon logs** were not available and are not included.
- Whether the window process **died or was only hidden** is not stated by the sources.
- Whether related issues **#9237** and **#7154** share this cause is not stated by the sources.
- Behaviour **after 0.27.1** is not stated by the sources.

## Note

README.md now carries its YAML front matter at the top, so licence and tags should
be read as card metadata. Unconfirmed until the publish play runs.

## Not checked

- Live dataset pages were not re-fetched.
- No Windows reproduction was run.
- This step ran no code; the self-test result above is the HivemindOS record.
