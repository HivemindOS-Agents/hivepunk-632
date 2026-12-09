UNTESTED: made by an AI agent. Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project. Browser and host results are UNTESTED until the host self-test runs.

# aeon-skill-schedule-checker-632

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Offline, standard-library-only checker for the aeon skill ordering rule:
the scheduler picks the first matching skill, so day-specific skills must
come before daily skills and heartbeat must be last. No network.

## Usage

From this folder:

~~~
python3 self_test.py
python3 schedule_check.py schedule.json
python3 schedule_check.py --json schedule.json
python3 schedule_check.py --names monday-only,daily,heartbeat
python3 schedule_check.py --names daily,monday-only,heartbeat
printf '["monday-only","daily","heartbeat"]' | python3 schedule_check.py -
~~~

Input is a JSON list of strings or objects, e.g.:

~~~
["monday-only", "daily", "heartbeat"]
[{"name": "monday-only", "kind": "day-specific"}, {"name": "daily", "kind": "daily"}, {"name": "heartbeat", "kind": "heartbeat"}]
[{"name": "mon-report", "days": ["monday"]}, {"name": "daily", "kind": "daily"}]
{"skills": ["monday-only", "daily", "heartbeat"]}
~~~

Kind inference when not given explicitly: a name containing a weekday
(monday..sunday) is day-specific, name `daily` is daily, a name starting
with `heartbeat` is heartbeat; anything else is `other` (no shadowing rule
applied to it, except it must not follow a misplaced heartbeat).
Exit codes: 0 order ok, 1 issues found, 2 bad usage / missing file /
invalid JSON / empty or malformed schedule. `--json` prints
{ok, issues, order, kinds, suggested_order} with sorted keys.
Flags found: shadowed, heartbeat_not_last, duplicate, duplicate_heartbeat.

## Worked examples (DERIVED, as implemented)

Pass: `[monday-only, daily, heartbeat]` -> `OK: monday-only -> daily -> heartbeat`, exit 0.

Shadowed: `[daily, monday-only, heartbeat]` ->
`FAIL shadowed: 'monday-only' (day-specific) is shadowed by 'daily' (daily) at index 0...`
plus `expected: monday-only -> daily -> heartbeat`, exit 1.

Heartbeat not last: `[monday-only, heartbeat, daily]` ->
`FAIL heartbeat_not_last: heartbeat 'heartbeat' is not last (index 1 of 2)...`, exit 1.

Duplicate: `[daily, daily, heartbeat]` -> `FAIL duplicate: duplicate skill 'daily' at index 1 (first at 0)`, exit 1.

## Limitations

UNTESTED: this code was not run locally by its author. Correctness is
UNKNOWN until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written
only by that host run); do not treat the examples above as observed output.
Limits: it checks only the documented ordering rule (day-specific before
daily, heartbeat last, no duplicates). It does not run the aeon scheduler,
read skill files, or validate that names/kinds exist in aeon; kind
inference from free-form names is heuristic, so pass explicit `kind`/
`days` for unusual names. Day-specific skills among themselves, and
daily-vs-other relative order, are not flagged.
