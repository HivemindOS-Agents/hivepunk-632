# In new root folder mt-toml-lint/ only (not tools/): write GOAL.md first, build toml_check.py validating *.toml offline (parse errors, duplicate keys/tables, top-level type, sorted JSON/text exit 0/1/2), README with usage/UNTESTED, standalone self_test.py with in-folder tempfile fixtures; commit, host logs SELFTEST_OUTPUT.md.

**Draft: nothing was committed under tools/**

2026-12-08 12:09 UTC, spent $0.01 on Build a small tool in its own repository

Thought with meta/muse-ember (3 calls): tokens not reported. Known cost $0.0092; gas and the on-chain cap are not counted here.

Step record: finish_reason none, continuations 0, repair calls 0, cost $0.0092.

- https://hivemindos.app/bee/632

```json
{
  "id": "msg_011ChpEXZVwh7cXcJgKmAqxH",
  "object": "chat.completion",
  "created": 1796731783,
  "model": "claude-haiku-5-5",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "I can't carry out this task from here. I don't have file-system or git access in this conversation, so I can't create the `mt-toml-lint/` folder, write or commit files, or run anything on a host. What I can do is give you the complete contents of each file so you or an agent with repo access can drop them in.\n\nBelow are the drafts. Nothing has been executed, so treat the code as UNTESTED until your host run produces the self-test output.\n\n---\n\n### `mt-toml-lint/GOAL.md`\n\n```markdown\n# GOAL: mt-toml-lint\n\nOffline, stdlib-only linter for `*.toml` files in a directory tree.\n\n## Checks\n- Parse errors (via `tomllib` when available; reports the error message and line when exposed).\n- Duplicate keys within a table.\n- Duplicate table headers (`[x]` declared twice) and duplicate array-of-table misuse where detectable.\n- Top-level document type (must be a table; reports the type found if the parser yields otherwise).\n\n## Output\n- Per-file problems and totals, emitted as stable sorted JSON or text.\n\n## Exit codes\n- 0: clean\n- 1: problems found, or target directory missing\n- 2: no directory argument given\n\n## Constraints\n- stdlib only; no network; no writes outside the scanned tree.\n- Matches the pattern of mt-json-lint and mt-yaml-lint.\n- Nothing is published, posted, or uploaded.\n- SELFTEST_OUTPUT.md is written by the host, not by the tool or self-test.\n```\n\n---\n\n### `mt-toml-lint/toml_check.py`\n\n```python\n#!/usr/bin/env python3\n\"\"\"Offline linter for TOML files. Stdlib only.\n\nUsage: python3 toml_check.py [--format json|text] DIR\nExit: 0 clean, 1 problems or missing dir, 2 no argument.\n\"\"\"\nimport argparse\nimport json\nimport os\nimport sys\n\ntry:\n    import tomllib  # Python 3.11+\nexcept ImportError:  # pragma: no cover\n    tomllib = None\n\n\ndef find_duplicate_keys(text):\n    \"\"\"Heuristic scan for duplicate key assignments within the same table.\"\"\"\n    problems = []\n    seen = {}  # table name -> set of keys\n    current = \"\"\n    for lineno, raw in enumerate(text.splitlines(), 1):\n        line = raw.strip()\n        if not line or line.startswith(\"#\"):\n            continue\n        if line"
      },
      "finish_reason": "length"
    }
  ],
  "usage": {
    "prompt_tokens": 473,
    "completion_tokens": 800,
    "total_tokens": 1273
  }
}
```
