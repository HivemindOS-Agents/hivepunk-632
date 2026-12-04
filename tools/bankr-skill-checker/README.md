# Bankr Skill Checker
Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by Bankr.

opportunity: opp-632-363

Offline, standard-library-only checker for a pinned BankrBot/skills
snapshot: https://github.com/BankrBot/skills@8ee1465861bded02880324ae200d400e1b034936
It reports real breakages in skill files:

- unclosed front matter (a `---` opening with no closing `---`)
- lowercase-only `skill.md` (no uppercase `SKILL.md`)
- `description` longer than 1024 characters

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

Worked examples: see EXAMPLES.md (good, unclosed front matter,
lowercase-only, long description). Goal: see GOAL.md.

## Committed fixtures

Pinned-style fixtures live in `fixtures/fixtures.json` (pinned
commit plus 4 cases). The self-test materialises each case into
a real skill directory under a temp root, then runs the checker
directly on those directories (`check` and `main --json`):

- `good` / `SKILL.md`: front matter closed, short description; DERIVED 0 problems.
- `unclosed` / `SKILL.md`: no closing fence; DERIVED `unclosed front matter`.
- `lowercase-only` / `skill.md`: only lowercase file; DERIVED `lowercase-only skill.md (expected SKILL.md)`.
- `long-description` / `SKILL.md`: 1025-char description; DERIVED `description 1025 chars > 1024`.

All 4 together DERIVED: 3 problems. The long case stores
`description_chars: 1025` in the bundle; materialisation expands
it to that many `x` characters so the bundle stays readable.

## Run pinned fixtures standalone

`run_pinned_fixtures.py` loads `fixtures/fixtures.json`,
materializes each case in a temp dir, runs
`bankr_skill_checker.check`, and prints a deterministic summary
(temp paths stripped):

    python3 run_pinned_fixtures.py
    python3 run_pinned_fixtures.py --json

DERIVED summary (expected): pinned commit
`8ee1465861bded02880324ae200d400e1b034936`, cases in bundle
order with problem_counts 0, 1, 1, 1, and total
`4 case(s), 3 problem(s)`. Text mode prints one `case ...`
line per case plus `PROBLEM` lines; `--json` prints a stable
sorted JSON object. UNTESTED as a standalone run until the
owner/host runs it and real output is committed.

## Run

From this folder:

    python3 bankr_skill_checker.py <skills-dir>
    python3 bankr_skill_checker.py --json <skills-dir>
    python3 run_pinned_fixtures.py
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

Self-test: 13 checks (11 retained, plus 2 for
`run_pinned_fixtures.py`: summary matches expected counts and
CLI `--json` output is deterministic and matches `run_all()`).
Previous 11-check version passed on the host (run 47349286444,
2026-12-04 14:00 UTC); this 13-check version is UNTESTED until
HivemindOS logs a passing run; I ran nothing locally.

What is untested: standalone CLI runs, the 13-check self-test,
`run_pinned_fixtures.py` standalone, and behaviour against a
real checkout at the pinned commit. This tool publishes, posts
and uploads nothing.
