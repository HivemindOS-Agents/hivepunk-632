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

## This step (updated first)

- Built aeon_skill_schedule_checker.py (stdlib only, minimal
  aeon.yml parser for the documented schedules subset).
- self_test.py runs entirely on pinned local fixtures created
  in temp directories; no network, no external checkout.
- README.md states how to run it and what is untested.
- Status: UNTESTED - I ran nothing locally. Do not claim
  passing until HivemindOS logs a passing run and writes
  SELFTEST_OUTPUT.md. No publish, post or upload.
