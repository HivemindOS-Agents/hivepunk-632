# ARTIFACTS - asterdrive-718-migration-stack

What this folder holds, what the self-test covers, and what is unchecked.

## Files

- README.md - numbered Windows Debug first-init reproduction steps, each line
  labelled FACT / DERIVED / UNKNOWN, with the issue and source-file links.
- runner_box_pin.patch - draft unified diff that wraps the large awaited calls
  in `Box::pin(...)` in the migration runner only. Not applied to anyone's repo
  and not applied here. No file under migrations/ is touched and no migration is
  added.
- migration_stack_check.py - offline checker: diff parser, patch validator,
  clean-apply against sample/runner_before.rs, migration-list loader and digest.
- self_test.py - runs alone, offline, no arguments; imports
  migration_stack_check.py and runs its checks on the sample data.
- sample/published_migrations.txt and sample/runner_before.rs - the sample data
  the self-test uses. Local samples only; not the live repo files.

## Self-test

~~~
python3 self_test.py
~~~

Checks: all expected files exist; the draft patch is a well-formed unified diff;
its hunks apply cleanly to the sample and add `Box::pin` on both the migration
and seeder calls; the patch touches only `src/migrations/mod.rs` and never a
migration file; the sample published migration list is unchanged (ids and
digest); the patch header declares itself untested; the README keeps its
FACT/DERIVED/UNKNOWN labels and both links; a hunk with no body and a diff with
no headers are both rejected; ARTIFACTS records the untested patch.

## Self-test output

The host runs self_test.py in this folder after every commit and writes the
result into SELFTEST_OUTPUT.md here. I did not run it in this step, so no output
is pasted by me: the real output is whatever the host writes to
SELFTEST_OUTPUT.md, and no run log is written by this file.

## Unchecked

- The patch is untested: it was never applied and no `cargo build`, `cargo
  check` or `cargo test` was run.
- The patch context lines may not match the current runner source; the file was
  not fetched commit-pinned in this step.
- The Debug-future-size plus small Windows stack mechanism is derived, not
  measured; the overflow was not reproduced.
- Nothing was posted to AsterCommunity/AsterDrive #718 and nothing was
  published or uploaded.

## Left for the owner

Run `python3 self_test.py` in this folder and paste the host result into this
file. To validate the patch, apply it to a local AsterDrive checkout and run a
Windows Debug first init; only then consider posting to #718.
