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
- ARTIFACTS.md - this file.

## Self-test

~~~
python3 self_test.py
~~~

## Self-test output

Pending: the writing step did not run the self-test and no output is
fabricated here. The proof is the host run after this commit, written
by HivemindOS to SELFTEST_OUTPUT.md in this folder; check that file
for the real PASS lines, check count and EXIT value before relying on
the checker.

## Unchecked

- Fixtures are synthetic samples in the documented shape, not fetched
  from the live aeonfun/aeon snapshot at the pinned commit; the real
  `aeon.yml` keys at that commit were not compared.
- The YAML subset parser does not handle anchors or nested maps.
- No local self-test run by the writing step; the host run is the proof.
- Nothing was posted, published or uploaded.

## Left for the owner

Check SELFTEST_OUTPUT.md after the host run, then compare the embedded
fixtures against a real checkout of aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823 and adjust the parser subset
if the live `aeon.yml` uses other keys.
