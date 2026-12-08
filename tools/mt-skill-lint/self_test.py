#!/usr/bin/env python3
"""Self-test for skill_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import skill_check as sc  # noqa: E402

COMMIT = "0123456789abcdef" * 2 + "01234567"
SHA = "0123456789abcdef" * 4
CLEAN = ("---\nname: alpha\ndescription: Does alpha.\n---\n# Alpha\n"
         "Uses the alpha skill.\nsource commit: " + COMMIT + "\nsha256: " + SHA + "\n")
NO_FIELD = "---\nname: alpha\n---\n# Alpha\nNo references here.\n"
NO_FRONT = "# Alpha\nPlain notes, nothing referenced.\n"
NO_PIN = "---\nname: a\ndescription: d\n---\nMentions a plugin with no pin.\n"
HASH_ONLY = ("---\nname: a\ndescription: d\n---\nPlugin pin sha256: " + SHA + "\n")
BINARY = ("---\nname: a\ndescription: d\n---\nRun tool.exe and load lib.DLL plus core.so and x.dylib.\n")


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-skill-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def t_clean_passes():
    assert sc.lint_text(CLEAN) == [], sc.lint_text(CLEAN)
    with make_dir() as tmp:
        write(tmp, "SKILL.md", CLEAN)
        write(tmp, "sub/SKILL.md", CLEAN)
        assert sc.main([tmp]) == 0
        assert sc.main(["--json", tmp]) == 0
        result = sc.scan_dir(tmp)
        assert result["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, result
        assert [f["file"] for f in result["files"]] == ["SKILL.md", "sub/SKILL.md"]


def t_missing_fields():
    assert sc.lint_text(NO_FIELD) == ["front-matter: missing or empty description"], sc.lint_text(NO_FIELD)
    assert sc.lint_text(NO_FRONT) == ["front-matter: missing or unclosed --- block"]
    empty_name = "---\nname: \ndescription: d\n---\nNotes.\n"
    assert sc.lint_text(empty_name) == ["front-matter: missing or empty name"]
    unclosed = "---\nname: a\ndescription: d\n# no close\n"
    assert sc.lint_text(unclosed) == ["front-matter: missing or unclosed --- block"]


def t_missing_pin_and_hash():
    assert sc.lint_text(NO_PIN) == [
        "pin: skill/plugin referenced without 40-hex source commit",
        "pin: skill/plugin referenced without 64-hex SHA-256"], sc.lint_text(NO_PIN)
    assert sc.lint_text(HASH_ONLY) == [
        "pin: skill/plugin referenced without 40-hex source commit"], sc.lint_text(HASH_ONLY)
    assert sc.lint_text("") == ["front-matter: missing or unclosed --- block"]


def t_binary_refs():
    assert sc.lint_text(BINARY) == [
        "binary: .dll reference", "binary: .dylib reference",
        "binary: .exe reference", "binary: .so reference"], sc.lint_text(BINARY)
    clean_text = "---\nname: a\ndescription: d\n---\nNotes about executables generally.\n"
    assert sc.lint_text(clean_text) == [], sc.lint_text(clean_text)


def t_parse_front_matter_api():
    assert sc.parse_front_matter(CLEAN) == {"description": "Does alpha.", "name": "alpha"}
    assert sc.parse_front_matter(NO_FRONT) is None
    assert sc.parse_front_matter("---\nname: a\n") is None


def t_cli_errors_and_exit_codes():
    with make_dir() as tmp:
        write(tmp, "SKILL.md", BINARY)
        assert sc.main([tmp]) == 1
    assert sc.main([]) == 2
    assert sc.main(["--bogus"]) == 2
    assert sc.main(["a", "b"]) == 2
    assert sc.main([str(BASE / "mt-skill-tmp-missing-xyz")]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "SKILL.md", NO_PIN)
        result = sc.scan_dir(tmp)
        obj = json.loads(json.dumps(result, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"]
        assert obj["files"][0]["ok"] is False
        assert obj["totals"]["problems"] == 2
        assert sc.scan_dir(tmp) == result


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "skill_check.py", "SKILL.md", "SHA-256"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("skill_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_clean_passes, t_missing_fields, t_missing_pin_and_hash,
         t_binary_refs, t_parse_front_matter_api, t_cli_errors_and_exit_codes,
         t_json_shape_stable, t_readme_goal_and_no_network]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS " + t.__name__.replace("t_", "", 1))
        except Exception as exc:
            failed += 1
            print("FAIL %s: %r" % (t.__name__, exc))
    print("self_test: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
