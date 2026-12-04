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

- Disclosure checks: added 2 self-test checks -
  t_readme_disclaimer_first_line_under_title (README line 1,
  immediately under the title, is exactly the required
  disclaimer) and t_agent_app_json_third_party_bankr
  (agent-app.json parses to {"thirdParty": "Bankr"}).
  Retained all 9 existing checks; 11 total.
- README.md: moved the exact disclaimer to be the first line
  under the title (opportunity line now follows it), and
  updated the stated check count to 11.
- Status: host self-test in inputs passed the previous
  9-check version (run 47346525012, 2026-12-04 13:43 UTC).
  This step's 11-check version is UNTESTED: I ran nothing
  locally; do not claim passing until HivemindOS logs a
  passing run. No publish, post or upload.
