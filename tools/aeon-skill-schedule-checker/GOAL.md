# GOAL - aeon-skill-checker (pinned-aeon skill and schedule checker)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not
affiliated with or endorsed by aeonfun/aeon.

Pinned snapshot: aeonfun/aeon commit
43516abfa6ed578c3ff40f740b7279f3a0bd7823

Goal: a standalone offline, standard-library-only checker that
reports real breakages in a pinned local snapshot of aeon-style
skills and schedules, plus a self-test that proves it on pinned
fixtures without network access.

Rules checked:
- SKILL.md: unclosed front matter; missing/empty name or
  description; description over 1024 characters
- aeon.yml: schedules missing/empty; missing name or skill;
  duplicate schedule names; schedule with neither valid 5-field
  cron nor reactive events; bad cron; unknown skill reference

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN
(never guessed). Anything not in the local fixture is UNKNOWN.

## This step (written first)

- New tool folder: GOAL.md, README.md, aeon_skill_schedule_checker.py,
  self_test.py.
- The checker file here is a verbatim copy of the checker already
  committed at tools/opp-632-364/aeon_skill_schedule_checker.py.
  Its logic is unchanged and that original file is not touched;
  the copy exists so this folder runs standalone (a tool's self-test
  only sees its own folder).
- self_test.py: standalone, no arguments, no network. It builds
  pinned fixtures in temp dirs, imports the checker's own code,
  runs 12 checks, prints PASS/FAIL per check, exits 0 only when
  every check passes.
- Pinned expectations: good snapshot = 0 problems; the unclosed
  fixture = exactly 3 problems (unclosed front matter, schedule 0
  bad cron 'not a cron', schedule 1 duplicate name dup) with no
  unknown-skill problem, because an unclosed SKILL.md still
  registers its parsed name.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing
  until it shows a passing run. No publish, post or upload. The
  attribution-docs-check-fixtures target is untouched.
