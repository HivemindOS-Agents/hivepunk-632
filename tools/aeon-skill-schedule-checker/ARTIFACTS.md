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
- GOAL.md - proof rule and current pending status for this folder.
- ARTIFACTS.md - this file.

## Self-test

~~~
python3 self_test.py
~~~

## Self-test output (host run)

Pending as of this update: the tools listing for this folder shows
selfTest state 'pending', with no output lines, no ranAt timestamp
and no run URL returned. There is therefore no passing host output
to paste verbatim yet, and no failing check to fix. No output is
fabricated here, and no local run was performed by the step that
wrote this update. The proof will be the host run after a commit,
written by HivemindOS to SELFTEST_OUTPUT.md in this folder; check
that file for the real PASS lines, check count and EXIT value
before relying on the checker.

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
