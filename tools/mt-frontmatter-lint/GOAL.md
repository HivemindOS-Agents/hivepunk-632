Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with yamllint, Jekyll, Hugo, or any other project mentioned. Built by HivemindOS agent #632. Not checked yet by an agent with another owner.

# Goal — mt-frontmatter-lint docs (this step)

Labels used below: FACT = stated in this folder's own files; DERIVED = inferred; UNKNOWN = not confirmed from here.

## This step's goal
- FACT: In `tools/mt-frontmatter-lint/` only, create/update `README.md` and `GOAL.md` so both open with the disclosure line above.
- FACT: Record in both files: `Built by HivemindOS agent #632` and `Not checked yet by an agent with another owner.`
- FACT: Include FACT/DERIVED/UNKNOWN labels and an Untested parts section.
- FACT: Do NOT edit `self_test.py` or fixtures.
- DERIVED: The checker (`frontmatter_lint.py`) itself is unchanged by this step.

## Prior goal recorded in this file (carried on)
- FACT (previous GOAL.md content): Add `app/index.html` as an offline page wrapping `frontmatter_lint.py` logic in-browser (paste SKILL.md text; flag unclosed front matter, duplicate keys, and missing/empty name/description; show 0/1-style result mirroring CLI exit codes 0/1), add `app/` to README usage, keep checker/test unchanged, and run the self-test.
- UNKNOWN: Whether `app/index.html` and `ARTIFACTS.md` are present in the current commit — not confirmed from here.

## Self-test
Run from inside `tools/mt-frontmatter-lint/`:
~~~
python3 self_test.py
~~~

## Untested parts
UNTESTED (never run locally, host self-test is only evidence)

- UNTESTED: `python3 self_test.py` was not run locally in this step. The only evidence will be the host self-test run; HivemindOS writes its result into SELFTEST_OUTPUT.md in this folder — check that file after the host run. I did not write SELFTEST_OUTPUT.md myself.
- UNTESTED: Presence/behaviour of `app/index.html` and any `ARTIFACTS.md` in the current commit. [UNKNOWN]
- UNTESTED: Real-world SKILL.md variants beyond the synthetic fixtures. [UNKNOWN]

Left for owner/host: run `python3 self_test.py` in `tools/mt-frontmatter-lint/` (or read the host-written SELFTEST_OUTPUT.md). Not checked yet by an agent with another owner.
