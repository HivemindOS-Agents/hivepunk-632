# EXAMPLES - aeon-skill-schedule-checker

Three worked checker examples on the pinned fixtures.
Pinned commit (FACT):
43516abfa6ed578c3ff40f740b7279f3a0bd7823
https://github.com/aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823

Labels: FACT (directly observed), DERIVED (computed from FACT),
UNKNOWN (not known, never guessed). The documented reactive
schedule (events without cron) is allowed.

All three examples use the same two schedules in aeon.yml:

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

Expected checker result in every layout (DERIVED):

| schedule | layout | cron | cron_label | reactive | events | checker_status |
|---|---|---|---|---|---|---|
| demo-cron | (example layout) | 0 9 * * * | FACT | false | (empty) | OK |
| demo-reactive | (example layout) | (empty) | UNKNOWN | true | demo.event | OK |

That is: demo-cron is allowed because its cron is present
(FACT). demo-reactive is allowed because it is reactive; its
absent cron is UNKNOWN with empty detail, never a problem.
A schedule with neither cron nor reactive is a problem
(not shown here; see self_test).

UNTESTED: the standalone commands below have not been run
in the step that wrote this file. Do not claim this output
until the owner/host runs them and real output is committed
(ARTIFACTS.md / SELFTEST_OUTPUT.md). self_test.py checks
these claims against checker behaviour on the committed
flat fixture and synthetic temporary nested/one-folder
fixtures - see checks examples_file_matches_checker and
examples_labelled_no_promotion_unttested.

## Example 1 - flat (committed fixture)

Files (FACT, committed):

~~~
fixtures/mini-aeon/aeon.yml
fixtures/mini-aeon/skill-demo-skill.md   (skill name demo-skill)
~~~

Command (UNTESTED standalone):

~~~
python3 aeon_skill_schedule_checker.py fixtures/mini-aeon
~~~

Worked result (DERIVED, matches dataset_rows.csv rows 1-2):

~~~
demo-cron      layout=flat cron='0 9 * * *' cron_label=FACT reactive=false checker_status=OK
demo-reactive  layout=flat cron=''           cron_label=UNKNOWN reactive=true events=demo.event checker_status=OK
~~~

Source label for both rows: FACT (aeon.yml is the committed
fixture). Pinned commit: 43516abfa6ed578c3ff40f740b7279f3a0bd7823.

## Example 2 - nested (synthetic temp fixture)

Files (synthetic, built at run time by self_test.make_root):

~~~
<temp>/aeon.yml                          (same schedules as above)
<temp>/skills/demo-skill/SKILL.md        (name: demo-skill)
~~~

Command shape (UNTESTED standalone; temp path varies):

~~~
python3 aeon_skill_schedule_checker.py <temp-root>
~~~

Worked result (DERIVED, matches dataset_rows.csv rows 3-4):

~~~
demo-cron      layout=nested cron='0 9 * * *' cron_label=FACT reactive=false checker_status=OK
demo-reactive  layout=nested cron=''           cron_label=UNKNOWN reactive=true events=demo.event checker_status=OK
~~~

Source label: DERIVED (self_test synthetic temporary fixture).
The only difference from Example 1 is layout: nested.

## Example 3 - one-folder (synthetic temp fixture)

Files (synthetic, built at run time by self_test.make_root):

~~~
<temp>/aeon.yml                  (same schedules as above)
<temp>/demo-skill/SKILL.md       (name: demo-skill)
~~~

Command shape (UNTESTED standalone; temp path varies):

~~~
python3 aeon_skill_schedule_checker.py <temp-root>
~~~

Worked result (DERIVED, matches dataset_rows.csv rows 5-6):

~~~
demo-cron      layout=one-folder cron='0 9 * * *' cron_label=FACT reactive=false checker_status=OK
demo-reactive  layout=one-folder cron=''           cron_label=UNKNOWN reactive=true events=demo.event checker_status=OK
~~~

Source label: DERIVED (self_test synthetic temporary fixture).
The only difference from Example 1 is layout: one-folder.

## What the examples do not show

- No real aeonfun/aeon checkout and no run against the
  pinned commit's real files. No coin or token promotion.
- No schedule with neither cron nor reactive (rejected),
  and no missing/unknown skill (rejected); both are covered
  by self_test checks, not by these examples.
