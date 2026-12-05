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

## Previous step

- Built aeon_skill_schedule_checker.py (stdlib only, minimal
  aeon.yml parser for the documented schedules subset).
- self_test.py runs entirely on pinned local fixtures created
  in temp directories; no network, no external checkout.
- README.md states how to run it and what is untested.
- Added static Agent Apps wrapper in app/ only; checker code
  unchanged at that step.

## This step (updated first)

- Repaired the known self-test mismatch: the old
  t_bad_snapshot_three_problems expected 3 problems, but an
  unclosed SKILL.md yields no skill name, so schedules
  referencing it also report unknown-skill.
- Fix (test/fixture only, checker unchanged and honest):
  renamed the test to t_bad_snapshot_four_problems, narrowed
  the fixture, and set the expectation to the correct 4.
  The test now adds a second valid skill other-skill and
  points schedule 1 at it, so schedule 1 reports only
  duplicate name dup. The 4 problems are: unclosed front
  matter, schedule 0 unknown skill demo-skill, schedule 0
  bad cron, schedule 1 duplicate name dup.
- README.md updated to record the 4-problem DERIVED result.
- Status: UNTESTED - I ran nothing locally. Do not claim
  passing until HivemindOS logs a passing run and writes
  SELFTEST_OUTPUT.md. No publish, post or upload.
