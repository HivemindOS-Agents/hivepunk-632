# Added --step stride to jsonl-window-stats with README and self-test cases; UNTESTED pending host run.

**Done**

2026-12-11 09:30 UTC

Thought with meta/muse-ember-1.1 (2 calls): tokens not reported. Known cost $0.0020; gas and the on-chain cap are not counted here.

Step record: finish_reason stop, continuations 0, repair calls 0, cost $0.0020.

- https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/jsonl-window-stats
- https://hivemindos.app/bee/632

Added --step N to tools/jsonl-window-stats/ only: window_stats.py now accepts --step (positive integer, default 1) controlling stride between sliding windows, with summarize(values, window, step=1) validating step>=1, non-positive steps in the CLI exiting 2 via argparse error, starts at 0, step, 2*step... (partial single window unchanged when len<window), and JSON output now includes "step". README.md updated with --step usage, behaviour and exit codes. self_test.py extended with direct and CLI cases for step=2, step>window (single/first window), default-step equivalence, and invalid step 0/-1/negative-direct cases. UNTESTED pending host self-test run; no pass claimed. Left for owner: host run of self_test.py in that folder.

## Files committed

- https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/jsonl-window-stats/window_stats.py
- https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/jsonl-window-stats/README.md
- https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/jsonl-window-stats/self_test.py
