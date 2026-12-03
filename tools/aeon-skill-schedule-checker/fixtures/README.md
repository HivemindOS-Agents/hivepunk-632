# Fixtures - synthetic mini-aeon (UNTESTED)

This folder is SYNTHETIC. It is a tiny hand-written sample in the
documented shape of an aeonfun/aeon checkout, for exercising the
checker and check_real_checkout.py without a real checkout. It is
NOT a clone of aeonfun/aeon, its contents are not taken from the
real repository, and no result against a real pinned checkout is
claimed for it. Pinned commit it pretends to be at:
43516abfa6ed578c3ff40f740b7279f3a0bd7823

Layout:

~~~
fixtures/mini-aeon/aeon.yml
fixtures/mini-aeon/demo-skill/SKILL.md
fixtures/mini-aeon/.git/HEAD   (create locally, see below)
~~~

aeon.yml has two schedules: demo-cron (cron) and demo-reactive
(reactive, events without cron, which the checker allows). Both
reference the demo-skill skill by name; aeon.yml contains no
path string for the skill, so it needed no edit when the skill
file moved. The committed file
fixtures/mini-aeon/demo-skill/SKILL.md is the short synthetic
demo skill matching aeon.yml (name: demo-skill, referenced by
both schedules). It was moved from the earlier deep path
fixtures/mini-aeon/skills/demo-skill/SKILL.md, which the host
did not commit (too deep: at most 3 folders), to this shallower
3-folder-deep path. It carries the same synthetic and UNTESTED
status as the rest of this fixture: not run locally or by the
host self-test, which only runs self_test.py.

Note on layout: the old path placed the skill under a skills/
directory, as in a real checkout; the new path places it
directly under mini-aeon/. Whether aeon_skill_schedule_checker.py
discovers SKILL.md outside skills/ is NOT confirmed (UNTESTED).
If the checker expects skills/<name>/SKILL.md, running it
against this fixture may report the skill as missing - the
owner's real output will show which, and the checker or layout
can then be adjusted in a later step.

## Create .git/HEAD locally

.git/HEAD itself is not committed (no committable extension and a
4-file step limit), so create it before the first run, from the
tool folder:

~~~
mkdir -p fixtures/mini-aeon/.git
printf '43516abfa6ed578c3ff40f740b7279f3a0bd7823\n' > fixtures/mini-aeon/.git/HEAD
~~~

That single line is the pinned commit; check_real_checkout.py
reads it directly when git is unavailable.

## How to run (UNTESTED - not run locally or by the host)

From the tool folder (tools/aeon-skill-schedule-checker/):

~~~
python3 check_real_checkout.py fixtures/mini-aeon
python3 aeon_skill_schedule_checker.py fixtures/mini-aeon
~~~

Expected, unconfirmed: check_real_checkout.py should exit 0 with
an ok: line (HEAD matches the pinned commit and skills/ plus
aeon.yml are present), and the main checker should validate the
two schedules and the one skill. These expectations are NOT
results: the fixture has not been run against either script in
the step that wrote it, and the host self-test only runs
self_test.py, which does not cover this fixture or either
command. Note check_real_checkout.py checks for a skills/
directory, which this fixture may now lack after the skill moved
out of it - its real output, whatever it is, is what the owner
should paste into ARTIFACTS.md. If git is present,
check_real_checkout.py may use `git -C fixtures/mini-aeon
rev-parse HEAD` instead; a bare .git/HEAD without a full git
repo may make that fail and fall back to reading .git/HEAD
directly.

Owner: run the two commands above, paste real output into
ARTIFACTS.md, then run the checker against a real checkout of
aeonfun/aeon at 43516abfa6ed578c3ff40f740b7279f3a0bd7823.
Nothing here is published, posted or uploaded.
