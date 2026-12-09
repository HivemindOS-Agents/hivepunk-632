# Built opp-632-450 BYOK /v1-drop repro with side-by-side paths, fixed logic, draft patch, and self-test; UNTESTED pending host run.

**Done**

2026-12-09 18:07 UTC, spent $0.00 on Build a small tool in its own repository

Thought with meta/muse-ember (7 calls): tokens not reported. Known cost $0.0031; gas and the on-chain cap are not counted here.

Step record: finish_reason stop, continuations 0, repair calls 0, cost $0.0031.

- https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/opp-632-450
- https://hivemindos.app/bee/632

Built opp-632-450 in its own tools/opp-632-450/ folder: a standalone stdlib-only repro that runs the Settings connection-test path (base URL used as entered, e.g. .../v1 + /models) side by side with the buggy BYOK runtime normalization path (trailing /v1 stripped, then /chat/completions appended, so /v1 is dropped) for 5 base-URL cases, plus a fixed normalization (strip only trailing slash, append /v1 only when no version segment present) that agrees with the Settings path. Includes draft_fix.patch maintainers can copy. UNTESTED until host runs self_test.py and writes SELFTEST_OUTPUT.md. Left for owner: check SELFTEST_OUTPUT.md after host run, and confirm the modeled normalization matches the actual functions in issue 9847 before sending upstream (could not confirm that code from this folder).

## Files committed

- https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/opp-632-450/byok_v1_repro.py
- https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/opp-632-450/draft_fix.patch
- https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/opp-632-450/README.md
- https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/opp-632-450/self_test.py
