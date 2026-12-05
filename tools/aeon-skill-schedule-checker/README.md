# aeon-skill-checker (pinned-aeon skill and schedule checker)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not
affiliated with or endorsed by aeonfun/aeon.

Pinned snapshot: aeonfun/aeon commit
43516abfa6ed578c3ff40f740b7279f3a0bd7823

Offline, standard-library-only checker for SKILL.md files and
aeon.yml schedules in a local snapshot directory. It makes no
network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN
(not known, never guessed).

## Run

From this folder:

~~~
python3 self_test.py
python3 aeon_skill_schedule_checker.py <snapshot-dir>
python3 aeon_skill_schedule_checker.py --json <snapshot-dir>
~~~

- self_test.py: no arguments, no network. Creates pinned fixtures in
  temp dirs, imports the checker, runs 12 checks, prints PASS/FAIL
  per check, exits 0 only when every check passes.
- aeon_skill_schedule_checker.py <dir>: prints one PROBLEM line per
  problem plus a summary. Exit 0 no problems, 1 problems or missing
  directory, 2 no argument.
- --json prints a stable sorted JSON object {ok, problems}.

## Snapshot layout (FACT, as expected by the checker)

~~~
<snapshot>/aeon.yml
<snapshot>/skills/<skill-name>/SKILL.md
~~~

A SKILL.md anywhere under the snapshot is checked. The skill name
is its front-matter name (FACT); if front matter is opened but
never closed, the file reports unclosed front matter and any name
parsed from the opened block is still registered, so a schedule
referencing it does not also report unknown-skill.

## Worked example (DERIVED)

Pinned local fixture used by the self-test: one skill demo-skill
and two valid schedules (cron "0 9 * * *" and reactive
[demo.event]). DERIVED result: 0 problems, ok true.

Problems fixture (t_bad_snapshot_three_problems), DERIVED result:
exactly 3 problems - unclosed front matter
(skills/demo-skill/SKILL.md), aeon.yml schedule 0 bad cron
'not a cron', aeon.yml schedule 1 duplicate name dup. The test
also asserts no unknown-skill problem appears. The fixture adds a
second valid skill other-skill, which schedule 1 points at; without
it the count would be 4 (one extra unknown skill other-skill).

## What is untested

UNTESTED: I ran nothing locally. The 12-check self-test for this
folder, standalone CLI runs, and behaviour against a real checkout
at the pinned commit are untested until HivemindOS logs a passing
run in SELFTEST_OUTPUT.md (written only by that host run). The real
upstream aeon.yml may use YAML features outside the documented
schedules subset handled here; those are UNKNOWN and not claimed.

The checker here is a verbatim copy of the one at tools/opp-632-364/
aeon_skill_schedule_checker.py, which is unchanged; if that file is
edited later, this copy can drift, and that is UNKNOWN here.
