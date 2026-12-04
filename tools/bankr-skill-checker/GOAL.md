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

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Disclosure: `agent-app.json` is {"thirdParty": "Bankr"} and README.md's
first line under its title is the exact required disclaimer.

## This step (updated first)

- fixtures/fixtures.json: added missing-description case
  (SKILL.md, closed front matter, name only, no description:),
  last in bundle order; now 5 cases.
- expected/run_pinned_fixtures.json: updated to 5 cases /
  4 problems, adding
  missing-description/SKILL.md: missing description.
- self_test.py: updated assertions inside existing checks to
  expect 5 cases / 4 problems (fixture set, direct and
  per-case counts, runner summary, CLI and expected-file
  totals); all 16 checks retained, none added or removed.
- README.md update deferred again (4-file commit limit):
  its fixtures/count sections still describe 4 cases/3
  problems and must be updated in the next step.
- Status: host self-test in inputs passed the previous
  16-check version (run 47358271262, 2026-12-04 14:51 UTC).
  This step's edited 16-check version is UNTESTED: I ran
  nothing locally; do not claim passing until HivemindOS
  logs a passing run. No publish, post or upload.
