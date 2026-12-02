# ARTIFACTS - aeon-skill-schedule-checker

## Files

- aeon_skill_schedule_checker.py - offline checker: `aeon.yml` subset
  parser, cron/interval/reactive schedule validation (reactive allowed
  without cron), skill / SKILL.md frontmatter validation, and the
  pinned fixtures (`GOOD_YML`, `GOOD_SKILLS`, `GOOD_SKILL_MD`) labelled
  with commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823.
- self_test.py - offline self-test, run alone with no arguments; imports
  the checker and checks the pinned fixtures, the allowed reactive
  schedule, and rejection cases (bad cron, unknown skill, duplicates,
  missing description, malformed YAML, non-positive interval).
- README.md - GOAL, usage, and untested notes.
- GOAL.md - proof rule and current passing status for this folder.
- ARTIFACTS.md - this file.

## Self-test

~~~
python3 self_test.py
~~~

## Self-test output (host run, pasted verbatim)

State: passed. Ran at: 2026-12-02 18:13 UTC.
Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46936993513
This is the host run recorded in SELFTEST_OUTPUT.md; the host returns only
the last lines, which are pasted here as returned. It is the sole proof for
this checker. No local run was performed by the step that wrote this update,
and no output is fabricated here. This supersedes the earlier pending status.

~~~
PASS duplicate skill is rejected
PASS skill missing description is rejected
PASS SKILL.md frontmatter parses
PASS malformed aeon.yml is rejected
PASS interval needs positive minutes
PASS README and ARTIFACTS record status
self_test: 12 check(s), 0 failed
EXIT=0
~~~

## Unchecked

- Fixtures are synthetic samples in the documented shape, not fetched
  from the live aeonfun/aeon snapshot at the pinned commit; the real
  `aeon.yml` keys at that commit were not compared.
- The YAML subset parser does not handle anchors or nested maps.
- No local self-test run by the writing step; the host run is the proof.
- Nothing was posted, published or uploaded.

## Left for the owner

Check SELFTEST_OUTPUT.md from the host run after this commit, then compare the embedded
fixtures against a real checkout of aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823 and adjust the parser subset
if the live `aeon.yml` uses other keys.
