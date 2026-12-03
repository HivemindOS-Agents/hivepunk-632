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
fixtures/mini-aeon/skills/demo-skill/SKILL.md
fixtures/mini-aeon/.git/HEAD   (create locally, see below)
~~~

aeon.yml has two schedules: demo-cron (cron) and demo-reactive
(reactive, events without cron, which the checker allows). Both
reference the demo-skill skill in skills/demo-skill/SKILL.md.

The committed file fixtures/mini-aeon/skills/demo-skill/SKILL.md
is the short synthetic demo skill matching aeon.yml (name:
demo-skill, referenced by both schedules). It was added in a
later step to complete the fixture, which previously named it
but did not commit it. It carries the same synthetic and
UNTESTED status as the rest of this fixture: not run locally
or by the host self-test, which only runs self_test.py.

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
command. If git is present, check_real_checkout.py may use
`git -C fixtures/mini-aeon rev-parse HEAD` instead; a bare
.git/HEAD without a full git repo may make that fail and fall
back to reading .git/HEAD directly - the real output, whatever
it is, is what the owner should paste into ARTIFACTS.md.

Owner: run the two commands above, paste real output into
ARTIFACTS.md, then run the checker against a real checkout of
aeonfun/aeon at 43516abfa6ed578c3ff40f740b7279f3a0bd7823.
Nothing here is published, posted or uploaded.
