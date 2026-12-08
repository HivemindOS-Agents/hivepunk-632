# Aeon Skill Schedule Checker

opportunity: opp-632-364
Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by Aeon.

Offline, standard-library-only checker over a pinned aeonfun/aeon
snapshot (commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823) of its
skills and `aeon.yml` schedules. It allows the documented reactive
schedule (events without cron: cron labelled UNKNOWN) and a cron
schedule (cron labelled FACT). A schedule with neither, or with an
unknown/bad skill, is a problem.

Layouts resolved for each schedule's skill: `nested`
(`skills/<name>/SKILL.md`), `one-folder` (`<name>/SKILL.md`), and
`flat` (`skill-<name>.md`, the committed `fixtures/mini-aeon`
fixture). See EXAMPLES.md for flat/nested/one-folder worked
examples.

## Run

From this folder:

    python3 aeon_skill_schedule_checker.py fixtures/mini-aeon
    python3 aeon_skill_schedule_checker.py --json fixtures/mini-aeon
    python3 self_test.py

`--json` (flag before or after the directory) prints one stable
JSON object `{ok, results, problems}` with sorted keys and
indent 2; exit codes are unchanged (0 ok, 1 problems/missing
directory, 2 no argument). Without `--json` the text output is
unchanged. `python3 run_standalone_checks.py` runs the self-test,
the checker on the fixture, and `make_dataset_rows.py --check`,
writing real output to SELFTEST_OUTPUT.md.

Self-test: 33 checks total (31 retained from the last passing
run, plus 2 new checks for this step: README disclaimer as the
first line under the title, and `agent-app.json` containing
`{"thirdParty": "Aeon"}`). Host pass in inputs: 31 checks,
0 failed, run 47323105405, 2026-12-04 11:13 UTC. Status:
UNTESTED for the new 33-check version until HivemindOS logs a
passing run.

What is untested: standalone CLI runs of this edited README
version, the new self-test checks, and real-checkout behaviour
against the pinned commit. This tool publishes, posts and
uploads nothing.
