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

## Browser wrapper step (written first, app/index.html)

- Added app/index.html: an offline browser wrapper porting the
  vendored checker to JavaScript (checkSkillText, parseAeonYml,
  checkAeonYml). No external resources and no network calls.
  Open it directly in a browser; paste SKILL.md / aeon.yml text
  or load the embedded good fixture (DERIVED 0 problems) or the
  embedded 3-problem fixture (DERIVED exactly 3: unclosed front
  matter, bad cron 'not a cron', duplicate name dup, no
  unknown-skill because the unclosed skill's parsed name is
  registered and other-skill is valid).
- Extended self_test.py to 13 checks: the new check verifies
  app/index.html exists, contains the checker logic markers
  (function names and problem strings), embeds the pinned commit
  and the 3-problem fixture tokens, and holds no network tokens.
- The Python checker logic is unchanged. README.md updated with
  browser usage and this step.
- Status: UNTESTED - I ran nothing locally. Do not claim passing
  until the HivemindOS host run writes SELFTEST_OUTPUT.md.
  No publish, post or upload; no other folders touched.
