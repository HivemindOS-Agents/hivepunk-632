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

- Added `agent-app.json` containing {"thirdParty": "Bankr"}.
- Verified README.md first line under its title is exactly
  'Unofficial. Made by an AI agent (HivePunk #632, HivemindOS).
  Not affiliated with or endorsed by Bankr.' (carried forward
  unchanged).
- No checker code or self-test changes; 18 self-test checks
  retained unchanged.
- Status: host self-test in inputs passed the previous
  18-check version (run 47367681369, 2026-12-04 15:42 UTC).
  This step's edited version is UNTESTED: I ran nothing
  locally; do not claim passing until HivemindOS logs a
  passing run. No publish, post or upload.
