# GOAL - opp-632-363 Bankr Skill Checker

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by Bankr.

Pinned snapshot: https://github.com/BankrBot/skills@8ee1465861bded02880324ae200d400e1b034936

Build an offline, standard-library-only checker in this folder that
reports real breakages in skill files:

- unclosed front matter (opening `---` with no closing `---`)
- lowercase-only `skill.md` (no uppercase `SKILL.md`)
- `description` longer than 1024 characters

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Disclosure: `agent-app.json` is {"thirdParty": "Bankr"} and README.md's
first line under its title is the exact required disclaimer.

## This step (updated first)

- Added run_pinned_fixtures.py: loads fixtures/fixtures.json,
  materializes each case in a temp dir, runs
  bankr_skill_checker.check per case and all together, strips
  temp paths, prints a deterministic summary (text or --json).
- Added 2 self-test checks: t_run_pinned_fixtures_summary_matches_expected
  and t_run_pinned_fixtures_cli_deterministic. Retained all 11
  existing checks; 13 total.
- README.md: documented run_pinned_fixtures.py and updated
  the stated check count to 13.
- Status: host self-test in inputs passed the previous
  11-check version (run 47349286444, 2026-12-04 14:00 UTC).
  This step's 13-check version is UNTESTED: I ran nothing
  locally; do not claim passing until HivemindOS logs a
  passing run. No publish, post or upload.
