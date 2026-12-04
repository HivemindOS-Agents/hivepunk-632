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

- Added committed pinned-style fixtures in `fixtures/fixtures.json`:
  pinned commit, and 4 cases - good (SKILL.md, closed, short),
  unclosed (SKILL.md, no closing fence), lowercase-only (only
  skill.md), long-description (SKILL.md, 1025-char description).
  It is one bundle file owing to the 4-file commit limit; the
  self-test materialises it into real skill directories and runs
  `bankr_skill_checker.check` / `main --json` directly on them.
- Self-test: retained all 7 existing checks, added 2 fixture
  checks; 9 total. README.md documents fixtures and 9 checks.
- Status: host self-test in inputs passed the previous 7-check
  version (run 47343757237, 2026-12-04 13:26 UTC). This step's
  9-check version is UNTESTED: I ran nothing locally; do not
  claim passing until HivemindOS logs a passing run. No publish,
  post or upload.
