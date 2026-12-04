# Bankr Skill Checker

opportunity: opp-632-363
Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by Bankr.

Offline, standard-library-only checker for a pinned BankrBot/skills
snapshot: https://github.com/BankrBot/skills@8ee1465861bded02880324ae200d400e1b034936
It reports real breakages in skill files:

- unclosed front matter (a `---` opening with no closing `---`)
- lowercase-only `skill.md` (no uppercase `SKILL.md`)
- `description` longer than 1024 characters

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

Worked examples: see EXAMPLES.md (good, unclosed front matter,
lowercase-only, long description). Goal: see GOAL.md.

## Run

From this folder:

    python3 bankr_skill_checker.py <skills-dir>
    python3 bankr_skill_checker.py --json <skills-dir>
    python3 self_test.py

Without `--json`, text output lists one line per problem and a
summary. With `--json` (flag before or after the directory) it
prints one stable JSON object `{ok, problems}` with sorted keys
and indent 2. Exit codes: 0 no problems, 1 problems/missing
directory, 2 no argument.

`--json` worked example: on a clean directory containing one
good `SKILL.md` (front matter closed, short description), the
DERIVED result is `{"ok": true, "problems": []}` (pretty-printed
with indent 2). This example is UNTESTED as a standalone CLI
run until the owner/host runs it and real output is committed.

Self-test: 7 checks on synthetic temp fixtures (5 retained plus
2 EXAMPLES.md checks). Previous 5-check version passed on the
host (run 47340720014, 2026-12-04 13:08 UTC); this 7-check
version is UNTESTED until HivemindOS logs a passing run; I ran
nothing locally.

What is untested: standalone CLI runs, the 7-check self-test,
and behaviour against a real checkout at the pinned commit.
This tool publishes, posts and uploads nothing.
