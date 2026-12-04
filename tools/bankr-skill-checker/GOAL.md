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

- Added expected/run_pinned_fixtures.json: the exact deterministic
  --json summary run_pinned_fixtures.py should print for
  fixtures/fixtures.json (sort_keys, indent 2, trailing newline).
- Added 1 self-test check: t_run_pinned_fixtures_json_matches_expected_file,
  comparing runner.main(['--json']) output string-exactly to that
  file and parsed equality to runner.run_all(). Retained all 13
  existing checks; 14 total.
- README.md: documented expected/run_pinned_fixtures.json and
  updated the stated check count to 14.
- Status: host self-test in inputs passed the previous
  13-check version (run 47352293172, 2026-12-04 14:17 UTC).
  This step's 14-check version is UNTESTED: I ran nothing
  locally; do not claim passing until HivemindOS logs a
  passing run. No publish, post or upload.
