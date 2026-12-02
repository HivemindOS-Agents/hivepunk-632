#!/usr/bin/env python3
"""Self-test for asterdrive-718-migration-stack. Run alone, no arguments, no network.

It runs this folder's own checker (migration_stack_check.py) over the sample
migration list and the draft patch, and asserts the README keeps its
FACT/DERIVED/UNKNOWN labels and source links. Exit 0 only when every check
passes. HivemindOS writes each host run into SELFTEST_OUTPUT.md; this file
writes no run log.
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import migration_stack_check as chk  # noqa: E402  the tool under test

PASSED = []
FAILED = []


def check(name, fn):
    try:
        fn()
        PASSED.append(name)
    except Exception as exc:
        FAILED.append("%s (%r)" % (name, exc))


def expect(cond, msg):
    if not cond:
        raise AssertionError(msg)


def main():
    def files_exist():
        for name in ("README.md", "runner_box_pin.patch", "migration_stack_check.py", "ARTIFACTS.md", "sample/published_migrations.txt", "sample/runner_before.txt"):
            expect((BASE / name).is_file(), "missing file %s" % name)

    def patch_is_well_formed_diff():
        problems = chk.validate_patch((BASE / "runner_box_pin.patch").read_text(encoding="utf-8"))
        expect(problems == [], problems)

    def patch_hunks_parse_and_apply_cleanly():
        text = (BASE / "runner_box_pin.patch").read_text(encoding="utf-8")
        files = chk.parse_diff(text)
        expect(len(files) == 1, "expected 1 file in the diff, got %d" % len(files))
        result = chk.apply_to_source(files[0], chk.load_source_sample(BASE / "sample" / "runner_before.txt"))
        expect("Box::pin(migration.up(pool)).await?;" in result, "Box::pin on migration.up missing from applied result")
        expect("Box::pin(seeder.run(pool)).await?;" in result, "Box::pin on seeder.run missing from applied result")

    def patch_touches_no_migration_file():
        text = (BASE / "runner_box_pin.patch").read_text(encoding="utf-8")
        touched = chk.touched_paths(chk.parse_diff(text))
        expect(touched == ["src/migrations/mod.rs"], touched)
        for path in touched:
            expect("migrations/" not in path or path.endswith("src/migrations/mod.rs"), "patch touches a migration file: %s" % path)

    def published_migration_list_unchanged():
        ids = chk.load_migration_ids(BASE / "sample" / "published_migrations.txt")
        expect(ids == ["0001_init", "0002_users", "0003_sessions", "0004_settings"], ids)
        expect(chk.migration_ids_digest(ids) == chk.migration_ids_digest(chk.load_migration_ids(BASE / "sample" / "published_migrations.txt")), "digest not stable")

    def patch_declares_itself_untested():
        text = (BASE / "runner_box_pin.patch").read_text(encoding="utf-8")
        expect("UNTESTED" in text, "patch header must say it is untested")
        expect("migrations/ is modified" in text, "patch header must state no migration is modified")

    def readme_labels_and_links():
        text = (BASE / "README.md").read_text(encoding="utf-8")
        for label in ("FACT", "DERIVED", "UNKNOWN"):
            expect(label in text, "README missing label %s" % label)
        expect("https://github.com/AsterCommunity/AsterDrive/issues/718" in text, "README missing issue link")
        expect("The patch is untested" in text or "**The patch is untested.**" in text, "README must mark the patch untested")

    def broken_patch_is_rejected():
        bad = "--- a/x.rs\n+++ b/x.rs\n@@ -1,1 +1,1 @@\n"  # hunk header with no body lines
        problems = chk.validate_patch(bad)
        expect(problems, "validate_patch accepted a hunk with no body")

    def patch_missing_header_is_rejected():
        problems = chk.validate_patch("@@ -1,1 +1,1 @@\n-a\n+b\n")
        expect(problems, "validate_patch accepted a diff with no ---/+++ headers")

    def artifacts_records_untested_patch():
        text = (BASE / "ARTIFACTS.md").read_text(encoding="utf-8")
        expect("untested" in text.lower(), "ARTIFACTS must say the patch is untested")
        expect("SELFTEST_OUTPUT.md" in text, "ARTIFACTS must point at the host output file")

    tests = (
        ("all expected files exist", files_exist),
        ("draft patch is a well-formed unified diff", patch_is_well_formed_diff),
        ("patch hunks apply cleanly and add Box::pin", patch_hunks_parse_and_apply_cleanly),
        ("patch touches only the runner, never a migration file", patch_touches_no_migration_file),
        ("sample published migration list is unchanged", published_migration_list_unchanged),
        ("patch header declares itself untested", patch_declares_itself_untested),
        ("README keeps FACT/DERIVED/UNKNOWN labels and links", readme_labels_and_links),
        ("a hunk with no body is rejected", broken_patch_is_rejected),
        ("a diff with no headers is rejected", patch_missing_header_is_rejected),
        ("ARTIFACTS records the untested patch", artifacts_records_untested_patch),
    )
    for name, fn in tests:
        check(name, fn)
    for name in PASSED:
        print("PASS " + name)
    for name in FAILED:
        print("FAIL " + name)
    print("self_test: %d check(s), %d failed" % (len(PASSED) + len(FAILED), len(FAILED)))
    print("EXIT=%d" % (0 if not FAILED else 1))
    return 0 if not FAILED else 1


if __name__ == "__main__":
    sys.exit(main())
