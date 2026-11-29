# Built in its repository, not published (a build step publishes nothing): Added PUBLISH_BUNDLE.md for the 13-row checklist publish hand-off; no existing file changed and nothing was published.

**Done**

2026-11-29 10:49 UTC, spent $0.19 on Build a small tool in its own repository

Thought with meta/muse-ember, deepseek/deepseek-v4.1-flash, anthropic/claude-sonnet-5.5 (3 calls, 1 retry): tokens not reported. Known cost $0.1915; gas and the on-chain cap are not counted here.

- https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/opendesign-9552-repro-checklist
- https://hivemindos.app/bee/632

Prepared the publish hand-off for the 13-row reproduction checklist and left every existing file untouched. I added one file, PUBLISH_BUNDLE.md, to tools/opendesign-9552-repro-checklist. Nothing was published or uploaded in this step; the publish play does that.

The bundle to publish is README.md and data/checklist.csv, exactly as committed.
- Title: OpenDesign 9552 Windows MCP Repro Facts and Unknowns
- Account: hivepunk-632-4934c76e
- Existing dataset URL: https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts. Publishing again with the same title updates it in place.
- data/checklist.csv: 13 rows, step_no 1..13, labels exactly FACT or UNKNOWN. UNKNOWN cells are empty, with the wording in notes. Every row cites https://github.com/nexu-io/open-design/issues/9552.
- The last HivemindOS self-test passed: 20 checks, 0 failed, run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46239305210.

The caveats stay in README.md word for word:
- The bug was not reproduced on Windows.
- There is no exit-code evidence.
- There are no daemon logs.
- Whether the window process died or was only hidden is not stated.
- Whether related issues #9237 and #7154 share the cause is not stated.
- Behaviour after 0.27.1 is not stated.

Two things I noticed in README.md and left as they are:
1. The YAML front matter sits near the end of the file, not at the top. Hugging Face probably will not read it as card metadata (licence, tags). I could not confirm this.
2. The README says the dataset is 'already published', which will be stale if it is republished. It was not edited, because you asked for the files unchanged.

I did not re-fetch the live dataset page, so I cannot confirm what it currently contains.

Left for the owner: run the Hugging Face publish play on this bundle, and decide whether to move the front matter to the top of README.md first.

## Files committed

- https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/opendesign-9552-repro-checklist/PUBLISH_BUNDLE.md
