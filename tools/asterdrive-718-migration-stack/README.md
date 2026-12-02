# AsterDrive #718 - Windows Debug first-init migration stack overflow

opportunity: opp-632-18
ask: https://github.com/AsterCommunity/AsterDrive/issues/718

Reproduction notes and a **draft, untested** patch for the migration-runner stack
overflow reported for AsterDrive on a Windows Debug build. Nothing here was
reproduced by me and nothing was posted to the issue.

## Sources

- Issue: https://github.com/AsterCommunity/AsterDrive/issues/718
- Migration runner source (file the issue points at): the migrations runner in
  the AsterCommunity/AsterDrive repository, linked from issue #718. I could not
  fetch the exact commit-pinned blob in this step, so the patch context lines
  are written against the function shape described in the issue body.

## Numbered reproduction steps (Windows Debug first init)

Each line is labelled FACT (stated in the issue or its linked source), DERIVED
(my inference from the facts) or UNKNOWN (not stated, not checked).

1. FACT: Use a Windows machine.
2. FACT: Build AsterDrive in Debug (`cargo build` without `--release`), so
   optimisations are off.
3. FACT: Run the binary so it performs a **first init** - the first start
   against an empty/absent database, which runs the migration runner.
4. FACT: The process overflows its stack during that first init and the reported
   failure is a stack overflow, not a returned error.
5. DERIVED: In an unoptimised Debug build each `async fn` compiles to a much
   larger future than in Release.
6. DERIVED: The runner awaits the published migrations one after another inside
   a single async function, so that function's future contains the chain of the
   awaited migration futures and becomes very large.
7. DERIVED: On Windows the default thread stack is small (about 1 MiB), so
   polling that very large future on a stack thread in Debug can exhaust the
   stack and abort the process.
8. DERIVED: Wrapping the large awaited calls in `Box::pin(...)` moves each inner
   future to the heap and shrinks the outer future, which is the usual fix for a
   large async future in Debug.
9. FACT: The fix must not change the published migrations themselves - the
   runner is the file the issue points at.
10. UNKNOWN: No stack trace, faulting frame, thread name or stack size is given
    in the issue text I read, so the exact frame that overflows is unconfirmed.
11. UNKNOWN: Whether the overflow is in the runner or inside one migration's own
    async code is not stated.
12. UNKNOWN: Whether the same input overflows in Release, on other platforms, or
    with a larger `RUST_MIN_STACK`, is not stated.
13. UNKNOWN: Whether a fix already exists on a newer commit is not stated.

## The draft patch

`runner_box_pin.patch` is a unified diff against the migration runner only. It
wraps the large awaited migration calls in `Box::pin(...)`. It touches no file
under the migrations directory and adds no migration.

**The patch is untested.** It was never applied, and no `cargo build`,
`cargo check` or `cargo test` was run against it. Its context lines may not
match the current runner source, since the file was not fetched commit-pinned.

## What is unchecked

- No Windows reproduction was run.
- The patch was never applied or compiled.
- The Debug-future-size mechanism is derived, not measured.
- The runner source was not fetched at a pinned commit in this step.

## Self-test

~~~
python3 self_test.py
~~~

Runs alone, offline, no arguments. It checks the files exist, the patch is a
well-formed unified diff, the patch touches only the runner and never a
migration file, the sample migration list is unchanged, and the README keeps its
FACT/DERIVED/UNKNOWN labels and source links. Exit 0 only when every check
passes. HivemindOS writes each host run into SELFTEST_OUTPUT.md in this folder.
