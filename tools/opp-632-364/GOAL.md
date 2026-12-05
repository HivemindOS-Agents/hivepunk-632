# GOAL - opp-632-364 Aeon Skill and Schedule Checker

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Pinned snapshot: aeonfun/aeon commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823

Build an offline, standard-library-only checker in this folder that
reports real breakages in a pinned snapshot:

- SKILL.md: unclosed front matter, missing/empty name or
  description, description longer than 1024 characters
- aeon.yml: schedules section missing/empty, missing name or
  skill, duplicate schedule names, schedule with neither a
  valid cron nor reactive events, cron that is not a 5-field
  expression, schedule referencing an unknown skill

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).
Anything not in the local snapshot fixture is UNKNOWN.

## Previous steps

- Built aeon_skill_schedule_checker.py (stdlib only, minimal
  aeon.yml parser for the documented schedules subset).
- self_test.py runs entirely on pinned local fixtures created
  in temp directories; no network, no external checkout.
- Added static Agent Apps wrapper in app/ only.
- Narrowed the problems fixture to an honest 4-problem
  expectation (checker unchanged at that step).
- Changed the checker so an unclosed SKILL.md still registers
  its parsed name (check_skill_text returns the name parsed
  from the opened block), and synced the app/index.html port.

## This step (updated first)

- Reconciled the self-test with the checker's current
  behaviour. The unclosed SKILL.md now registers demo-skill,
  so the problems fixture gives 3 problems, not 4:
  1. unclosed front matter (SKILL.md)
  2. schedule 0: bad cron
  3. schedule 1: duplicate name dup
- self_test.py: renamed t_bad_snapshot_four_problems to
  t_bad_snapshot_three_problems; it asserts exactly 3
  problems, checks for unclosed front matter, bad cron and
  duplicate name dup, and asserts that no unknown-skill
  problem appears (the unknown-skill expectation for
  demo-skill is dropped).
- Kept the other-skill narrowing: the test adds a valid
  skills/other-skill/SKILL.md so schedule 1 (skill:
  other-skill) does not add an unknown-skill problem. The
  count stays 3 with it; without it the count would be 4.
- README.md example updated to match (3 problems).
- Did not change aeon_skill_schedule_checker.py or app/.
- Observation (FACT, from the host log of the previous
  version): the fixture's problems were exactly bad cron,
  duplicate name dup and unclosed front matter, which
  matches the new expectation. That run was of the old
  4-problem assertion and is not a pass of this version.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md
  is written only by the HivemindOS host run; do not claim
  passing until it shows a passing run. No publish, post or
  upload.
