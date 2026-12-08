# opp-632-364 (snapshot checker)

opportunity: none

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Offline, standard-library-only snapshot checker. No network calls; publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 opp_check.py <dir>
python3 opp_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Synthetic fixtures in temp dirs inside this folder, imports opp_check.py, prints PASS/FAIL, exits 0 only on full pass.
- opp_check.py <dir>: checks aeon.yml and skills/*/SKILL.md under <dir>, one line per problem plus totals. Exit 0 clean, 1 problems/missing dir, 2 no argument/bad usage.
- --json prints stable sorted JSON {ok, problems, totals}.

## Rules (DERIVED, as implemented)

- aeon.yml schedules: each entry in the top-level schedules list must have a five-field cron (digits, *, /, comma, hyphen only). Bad values report: aeon.yml: schedule <n>: bad cron '<value>'.
- Duplicate schedule names: a name already seen reports: aeon.yml: schedule <n>: duplicate name '<name>' (n is the later entry, 0-based).
- SKILL.md front matter: file must start with --- and have a closing ---. Missing close reports: <path>: unclosed front matter. Front matter must contain name and description; missing description reports: <path>: missing description.
- Problems are sorted and deduplicated.

## Worked example (DERIVED)

Bad snapshot:

~~~
aeon.yml:
schedules:
- name: dup
  cron: not a cron
- name: dup
  cron: "0 * * * *"
skills/demo-skill/SKILL.md:
---
name: demo-skill
~~~

DERIVED problems (all four, sorted):

~~~
aeon.yml: schedule 0: bad cron 'not a cron'
aeon.yml: schedule 1: duplicate name 'dup'
skills/demo-skill/SKILL.md: missing description
skills/demo-skill/SKILL.md: unclosed front matter
~~~

Exit 1.

## Limitations

UNTESTED: ran nothing locally. Self-test, CLI runs and behaviour on real snapshots are untested until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only by that host run). The YAML/SKILL.md parsing is a small subset for the documented snapshot shape; other YAML features are UNKNOWN to this tool and not claimed.
