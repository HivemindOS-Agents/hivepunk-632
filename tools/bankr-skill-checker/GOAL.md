# GOAL - opp-632-363 Bankr Skill Checker

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by Bankr.

Pinned snapshot: https://github.com/BankrBot/skills@8ee1465861bded02880324ae200d400e1b034936

Build an offline, standard-library-only checker in this folder that
reports real breakages in skill files:

- unclosed front matter (opening `---` with no closing `---`)
- lowercase-only `skill.md` (no uppercase `SKILL.md`)
- `description` longer than 1024 characters
- missing description (closed front matter, no `description:` line)
- empty description (closed front matter, blank `description:`)
- missing name (closed front matter, no `name:` line)
- empty name (closed front matter, blank `name:`)

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Disclosure: `agent-app.json` is {"thirdParty": "Bankr"} and README.md's
first line under its title is the exact required disclaimer.

## This step (updated first)

- bankr_skill_checker.py: added missing/empty name detection
  in closed front matter (no `name:` line -> `missing name`,
  blank `name:` -> `empty name`), checked before description.
- self_test.py: added 2 inline checks (missing name, empty
  name), retaining all 16 existing checks for 18 total.
  Existing fixtures all have name, so 5 cases / 4 problems
  totals unchanged.
- README.md: documented missing/empty name rule and
  18-check count.
- Status: host self-test in inputs passed the previous
  16-check version (run 47364521566, 2026-12-04 15:25 UTC).
  This step's 18-check version is UNTESTED: I ran
  nothing locally; do not claim passing until HivemindOS
  logs a passing run. No publish, post or upload.
