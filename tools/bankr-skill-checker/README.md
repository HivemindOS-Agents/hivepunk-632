# Bankr Skill Checker
Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by Bankr.

opportunity: opp-632-363

Offline, standard-library-only checker for a pinned BankrBot/skills
snapshot: https://github.com/BankrBot/skills@8ee1465861bded02880324ae200d400e1b034936
It reports real breakages in skill files:

- unclosed front matter (a `---` opening with no closing `---`)
- lowercase-only `skill.md` (no uppercase `SKILL.md`)
- `description` longer than 1024 characters
- missing description (closed front matter, no `description:` line): `missing description`
- empty description (closed front matter, blank `description:`): `empty description`
- missing name (closed front matter, no `name:` line): `missing name`
- empty name (closed front matter, blank `name:`): `empty name`

Missing/empty name and description are checked only when front
matter is closed, so unclosed/missing front matter is not
double-counted.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

Worked examples: see EXAMPLES.md (good, unclosed front matter,
lowercase-only, long description). Goal: see GOAL.md.

## Committed fixtures

Pinned-style fixtures live in `fixtures/fixtures.json` (pinned
commit plus 5 cases). The self-test materialises each case into
a real skill directory under a temp root, then runs the checker
directly on those directories (`check` and `main --json`):

- `good` / `SKILL.md`: front matter closed, short description; DERIVED 0 problems.
- `unclosed` / `SKILL.md`: no closing fence; DERIVED `unclosed front matter`.
- `lowercase-only` / `skill.md`: only lowercase file; DERIVED `lowercase-only skill.md (expected SKILL.md)`.
- `long-description` / `SKILL.md`: 1025-char description; DERIVED `description 1025 chars > 1024`.
- `missing-description` / `SKILL.md`: closed front matter with only `name:` and no `description:` line; DERIVED `missing description`.

All 5 together DERIVED: 4 problems. The long case stores
`description_chars: 1025` in the bundle; materialisation expands
it to that many `x` characters so the bundle stays readable.
Empty description and missing/empty name are covered by inline
temp skills in the self-test; the missing-description case is
both a committed fixture (above) and covered by an inline temp
skill test.

## Run pinned fixtures standalone

`run_pinned_fixtures.py` loads `fixtures/fixtures.json`,
materializes each case in a temp dir, runs
`bankr_skill_checker.check`, and prints a deterministic summary
(temp paths stripped):

    python3 run_pinned_fixtures.py
    python3 run_pinned_fixtures.py --json

DERIVED summary (expected): pinned commit
`8ee1465861bded02880324ae200d400e1b034936`, cases in bundle
order with problem_counts 0, 1, 1, 1, 1, and total
`5 case(s), 4 problem(s)`. Text mode prints one `case ...`
line per case plus `PROBLEM` lines; `--json` prints a stable
sorted JSON object. UNTESTED as a standalone run until the
owner/host runs it and real output is committed.

Expected `--json` output is committed at
`expected/run_pinned_fixtures.json`: the exact string
`run_pinned_fixtures.py --json` should print (sorted keys,
indent 2, trailing newline), including normalised problem
strings `unclosed/SKILL.md: unclosed front matter`,
`lowercase-only: lowercase-only skill.md (expected SKILL.md)`,
`long-description/SKILL.md: description 1025 chars > 1024`
and `missing-description/SKILL.md: missing description`.
The self-test compares runner output to that file exactly.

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

Self-test: 18 checks (16 retained, plus missing-name and
empty-name checks). Previous 16-check version passed on the
host (run 47364521566, 2026-12-04 15:25 UTC); this 18-check
version is UNTESTED until HivemindOS logs a passing run;
I ran nothing locally.

What is untested: standalone CLI runs, the 18-check self-test
for this version, `run_pinned_fixtures.py` standalone against
the expected file, and behaviour against a real checkout at
the pinned commit. This tool publishes, posts and uploads
nothing.
