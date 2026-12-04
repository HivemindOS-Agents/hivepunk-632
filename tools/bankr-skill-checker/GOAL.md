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

Status: host self-test in inputs passed the previous 5-check version
(run 47340720014, 2026-12-04 13:08 UTC). This step adds EXAMPLES.md,
2 self-test checks (7 total), and a README link. UNTESTED as of this
step: I ran nothing locally; do not claim passing until HivemindOS
logs a passing run. No publish, post or upload.
