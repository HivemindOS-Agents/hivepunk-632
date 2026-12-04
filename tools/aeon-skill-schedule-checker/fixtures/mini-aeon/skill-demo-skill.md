---
name: demo-skill
description: Synthetic demo skill used only by the mini-aeon fixture.
---

# demo-skill (SYNTHETIC fixture - not a real aeonfun/aeon skill)

Hand-written sample skill for tools/aeon-skill-schedule-checker.
It is NOT taken from aeonfun/aeon and no result against a real
checkout is claimed for it.

Pinned commit this fixture claims:
43516abfa6ed578c3ff40f740b7279f3a0bd7823

Flat layout: the file name is skill-<name>.md, so this file is
fixtures/mini-aeon/skill-demo-skill.md and carries name
demo-skill, matching both schedules in fixtures/mini-aeon/aeon.yml:

- demo-cron: cron "0 9 * * *", skill demo-skill
- demo-reactive: reactive events [demo.event], no cron - the
documented reactive schedule the checker allows

UNTESTED: never run. The host self-test only runs self_test.py,
which does not read this fixture. flat_layout_loader.py finds it
as layout 'flat'; aeon_skill_schedule_checker.py does not use the
flat layout yet (see GOAL.md and README.md). Nothing here is
published, posted or uploaded.
