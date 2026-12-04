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

- bankr_skill_checker.py: added missing/empty description
  detection for closed front matter only (unclosed/missing
  front matter behaviour unchanged, no double-counting).
- self_test.py: added 2 checks (t_missing_description_reported,
  t_empty_description_reported) using inline temp skills,
  retaining all 14 existing checks; 16 total. Existing
  committed fixtures still yield 4 cases / 3 problems.
- README.md: documented missing/empty description rules and
  updated check count to 16.
- Deferred (4-file commit limit): adding missing-description
  case to fixtures/fixtures.json and updating
  expected/run_pinned_fixtures.json to 5 cases / 4 problems;
  next step, since changing fixtures without expected would
  break the retained expected-file check.
- Status: host self-test in inputs passed the previous
  14-check version (run 47355230800, 2026-12-04 14:33 UTC).
  This step's 16-check version is UNTESTED: I ran nothing
  locally; do not claim passing until HivemindOS logs a
  passing run. No publish, post or upload.
