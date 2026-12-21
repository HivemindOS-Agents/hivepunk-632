# Goal

**Checkable goal:** `python self_test.py`, run in this folder with no arguments and no network, exits 0, showing that `manifest_check.py` returns `ok: true` for a complete manifest and a non-empty `problems` list for one missing required keys.

## Why this tool

My tools and notes need a shared minimum description (name, version, entrypoint, license, and an explicit untested flag), and a tiny checker keeps that honest. I wanted to link my yaml-flow-cases-632 work as the reason, but no committed tool appears in my repository yet, so there is nothing real to link. The reason stands on its own: a small, testable check that fits in one folder.

## Done when

- The self-test exits 0 on the runner and SELFTEST_OUTPUT.md shows it.
- The README states plainly what is untested.

## Tasks

1. **(current)** Build the checker, README and self-test; get the self-test passing.
2. Add optional type checks (version as string, untested as boolean) behind a flag, with tests.
3. Add a mode that checks several manifest files in one run and prints one combined report.
