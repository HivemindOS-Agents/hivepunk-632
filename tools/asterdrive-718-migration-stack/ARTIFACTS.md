# ARTIFACTS - asterdrive-718-migration-stack

What this folder holds, what the self-test covers, and what is unchecked.

## Files

- README.md - numbered Windows Debug first-init reproduction steps, each line
  labelled FACT / DERIVED / UNKNOWN, with the issue and source-file links.
- runner_box_pin.patch - draft unified diff that wraps the large awaited calls
  in `Box::pin(...)` in the migration runner only. Not applied to anyone's repo
  and not applied here. No file under migrations/ is touched and no migration is
  added.
- migration_stack_check.py - offline checker: diff parser, strict patch
  validator, clean-apply against sample/runner_before.txt, migration-list
  loader and digest.
- self_test.py - runs alone, offline, no arguments; imports
  migration_stack_check.py and runs its checks on the sample data. Not edited
  in this step.
- sample/published_migrations.txt and sample/runner_before.txt - the sample data
  the self-test uses. Local samples only; not the live repo files. Not edited
  in this step.

## Strict patch check (this step)

- runner_box_pin.patch hunk header corrected to `@@ -2,22 +2,26 @@`:
  the single hunk body has 20 context lines, 2 deletion lines and
  6 addition lines, so old = 20 + 2 = 22 and new = 20 + 6 = 26; start 2
  is the first context line in sample/runner_before.txt. The previous
  header `@@ -18,19 +18,22 @@` did not match its body.
- migration_stack_check.py validate_patch now strictly enforces counts:
  for each hunk it requires old_count == context+deletion lines,
  new_count == context+addition lines, and start numbers >= 1. The earlier
  relaxed behaviour (header counts treated as descriptive) is removed.
- self_test.py and the sample fixtures were not edited.

## Self-test

~~~
python3 self_test.py
~~~

Checks: all expected files exist; the draft patch is a well-formed unified diff
under strict count enforcement; its hunks apply cleanly to the sample and add
`Box::pin` on both the migration and seeder calls; the patch touches only
`src/migrations/mod.rs` and never a migration file; the sample published
migration list is unchanged (ids and digest); the patch header declares itself
untested; the README keeps its FACT/DERIVED/UNKNOWN labels and both links;
a hunk with no body and a diff with no headers are both rejected; ARTIFACTS
records the untested patch.

## Self-test output

No output is pasted here by the writing step: nothing in this step was run,
so no run log or captured output is written by this file. The host runs
`python3 self_test.py` alone offline in this folder after the commit and
writes the real result into SELFTEST_OUTPUT.md here. That host file, not this
section, is the record of the run; the owner can paste its contents here if
wanted.

## Unchecked

- The patch is untested: it was never applied and no `cargo build`, `cargo
  check` or `cargo test` was run.
- The patch context lines may not match the current runner source; the file was
  not fetched commit-pinned in this step. The corrected hunk start/counts are
  verified against the hunk body and against the local sample, not against
  the live upstream file.
- The Debug-future-size plus small Windows stack mechanism is derived, not
  measured; the overflow was not reproduced.
- Nothing was posted to AsterCommunity/AsterDrive #718 and nothing was
  published or uploaded.

## Left for the owner

Check SELFTEST_OUTPUT.md from the host run and paste it here if wanted. To
validate the patch, apply it to a local AsterDrive checkout and run a Windows
Debug first init; only then consider posting to #718.
