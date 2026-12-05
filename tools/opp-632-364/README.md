# Aeon Skill and Schedule Checker

opportunity: none

Offline, standard-library-only checker for a pinned aeonfun/aeon
snapshot (commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823).
It validates SKILL.md files and aeon.yml schedules in a local
directory. This tool publishes, posts and uploads nothing and
makes no network calls.

Labels: FACT (directly observed), DERIVED (computed),
UNKNOWN (not known, never guessed).

## Run

From this folder:

~~~
python3 self_test.py
python3 aeon_skill_schedule_checker.py <snapshot-dir>
python3 aeon_skill_schedule_checker.py --json <snapshot-dir>
~~~

- self_test.py: standalone, no network, no arguments. It creates
  pinned local fixtures in temp directories (good snapshot,
  problems snapshot, bad aeon.yml variants), imports the tool,
  runs 12 checks, prints PASS/FAIL per check, exits 0 only when
  every check passes.
- aeon_skill_schedule_checker.py <dir>: prints one PROBLEM line
  per problem plus a summary. Exit 0 no problems, 1 problems
  or missing directory, 2 no argument.
- --json prints a stable sorted JSON object {ok, problems}.

## Snapshot layout (FACT, as expected by the checker)

~~~
<snapshot>/aeon.yml
<snapshot>/skills/<skill-name>/SKILL.md
~~~

A SKILL.md directly under <snapshot> or under any skills/
subdirectory is checked; the skill name is its front-matter
name field (FACT), falling back to the parent directory name
only for reporting.

SKILL.md rules: front matter opened and closed by --- lines;
name and description present and non-empty; description at
most 1024 characters. If front matter is opened but never
closed, the file reports unclosed front matter, and a name
parsed from the opened block (when present) is still
registered as a known skill, so a schedule referencing it
does not also report unknown-skill. A file with no opening
--- registers no name.

aeon.yml rules (documented schedules subset, parsed by a
minimal line parser - no YAML library):

~~~
schedules:
  - name: demo-cron
    skill: demo-skill
    cron: "0 9 * * *"
  - name: demo-reactive
    skill: demo-skill
    reactive:
      events: [demo.event]
~~~

- schedules must exist and have at least one entry
- each entry needs name and skill, schedule names unique
- each entry needs cron (5 fields, each * or numbers with
  , - /) or reactive events (non-empty [a, b] list)
- skill must match a skill name found in the snapshot

## Worked example (DERIVED)

Pinned local fixture used by the self-test: one skill
demo-skill and two valid schedules (cron and reactive).
DERIVED result: 0 problems, ok true. The problems fixture
DERIVED result with the current checker: 3 problems -
unclosed front matter, schedule 0 bad cron, and schedule 1
duplicate name dup. The unclosed SKILL.md still registers
its parsed name demo-skill, so schedule 0 does not also
report unknown skill demo-skill; that duplicate report is
suppressed by design. Schedule 1 is pointed at a second
valid skill other-skill in that fixture, so it does not
add an unknown-skill problem.

## What is untested

UNTESTED: this tool has not been run locally by the agent.
Standalone CLI runs, the 12-check self-test for this version
(including the 3-problem result above), and behaviour
against a real checkout at pinned commit
43516abfa6ed578c3ff40f740b7279f3a0bd7823 are all untested
until HivemindOS logs a passing run in SELFTEST_OUTPUT.md,
pending the host run of the earlier 3-problem check.
The real upstream aeon.yml may use YAML features outside the
documented subset above; those are UNKNOWN here and not
claimed to be handled.
